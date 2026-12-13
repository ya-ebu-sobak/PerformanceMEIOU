#!/usr/bin/env python -i

# Paradox file parsers and utilities for loading EU4 province sizes and positions
# by seboden 2017
# Optimized: skip sea and wasteland pixels when processing climate maps
# Fixed KeyError for unknown colors in provmap

import os
import sys
import math
import numpy as np
from PIL import Image

event_structure = """
country_event = {
    id = distance_calc.%d
    title = no_localisation
    desc = no_localisation
    picture = MEIOU_AND_TAXES_eventPicture

    is_triggered_only = yes
    hidden = yes

    immediate = {%s
    }

    option = {
        name = no_localisation
    }
}
"""

def get_file_path(filename, base_path=""):
    """Проверяет наличие файла в нескольких папках и возвращает полный путь к первому найденному."""
    possible_dirs = [
        base_path,
        os.path.join(base_path, "map"),
        os.path.join(base_path, "map", "map")
    ]
    for dir_path in possible_dirs:
        full_path = os.path.join(dir_path, filename)
        if os.path.isfile(full_path):
            return full_path
    raise FileNotFoundError(f"Файл '{filename}' не найден ни в одной из папок: {possible_dirs}")

def parse_line(line):
    s = line.strip()
    ss = s.split('"')
    tokens = []
    for i,sss in enumerate(ss):
        if i%2==0:
            sss = sss.replace("="," = ").replace("{"," { ").replace("}"," } ")
            if "#" in sss:
                sss = sss.split("#")[0]
                tokens.extend(sss.split())
                return tokens
            tokens.extend(sss.split())
        else:
            tokens.append('"%s"' % sss)
    return tokens

def parse_file(fn):
    def update(dic, new):
        if isinstance(new, dict):
            new = new.items()
        for key, val in new:
            if key not in dic:
                dic[key] = val
            elif isinstance(dic[key], list):
                dic[key].append(val)
            else:
                dic[key] = [dic[key], val]
    d = {}
    names = []
    stack = [(d,"")]
    tokens = []
    key = ""
    with open(fn,"rb") as f:
        ff = f.read()
        fff = ff.decode("iso-8859-1")
        for line in fff.splitlines():
            tokens += parse_line(line)
        for token in tokens:
            if token == "=":
                key = names.pop()
            elif token == "{":
                dd = {}
                update(stack[-1][0], {key: dd})
                stack.append((dd,key))
                key = ""
            elif token == "}":
                if len(stack[-1][0]):
                    update(stack.pop()[0], [(n,n) for n in names])
                else:
                    k = stack.pop()[1]
                    stack[-1][0][k] = []
                    update(stack[-1][0], [(k,n) for n in names])
                names = []
            else:
                names.append(token)
                if key:
                    update(stack[-1][0], {key: names.pop()})
                    key = ""
    return d

def SetCoordToProv(image, colorToProv):
    return {(x, y): colorToProv.get(image.getpixel((x, y)), -1)
            for x in range(image.width) for y in range(image.height)}

def SetColorToProv(defnt):
    colorToProv = {}
    lines = defnt.readlines()
    for line in lines[1:]:
        l = line.decode("latin-1").split(";")
        colorToProv[(int(l[1]), int(l[2]), int(l[3]))] = int(l[0])
    return colorToProv

def get_provgroup(f, op):
    for group in f:
        if len(f[group]) > 0:
            op[f[group][0]] = f[group][0:]

def calc_provgroup(f, n):
    ind = 0
    output1 = '%sgroup = {\n\t' % n
    output2 = ''
    for item in f:
        ind += 1
        output1 += '%s ' % item
        output2 += '%s_%d = {\n\t' % (n, ind)
        for prov in f[item]:
            output2 += '%s ' % prov
        output2 += '\n}\n'
    output1 += '\n}\n\n'
    return output1, output2

def calc_partgroup(f, ff, n, nn):
    ind = 0
    output = ''
    for item in f:
        ind += 1
        output += '%s_%d_%s = {\n\t' % (n, ind, nn)
        for prov in f[item]:
            for center in ff:
                if prov == center:
                    output += '%s ' % prov
                    break
        output += '\n}\n'
    return output

def add_provgroup(path, sea_prov):
    r = parse_file(get_file_path('region.txt', path))
    a = parse_file(get_file_path('area.txt', path))
    s = parse_file(get_file_path('superregion.txt', path))
    c = parse_file(get_file_path('continent.txt', path))

    for region in r:
        if region == 'valhalla_region' or region == 'adventure_region':
            r[region] = []
    
    for region in r:
        if 'areas' in r[region]:
            tl = []
            for area in r[region]['areas']:
                if area not in a:
                    print(f"Предупреждение: область '{area}' не найдена в area.txt, пропускаем")
                    continue
                if not a[area]:
                    print(f"Предупреждение: область '{area}' пуста, пропускаем")
                    continue
                try:
                    if int(a[area][0]) in sea_prov:
                        tl = []
                        break
                    tl.extend(a[area])
                except (ValueError, IndexError):
                    print(f"Ошибка в области '{area}': некорректные данные, пропускаем")
                    continue
            r[region] = list(tl)
        else:
            r[region] = []

    for sr in s:
        tl = []
        for region in s[sr]:
            tl.extend(r[region])
        s[sr] = list(tl)

    for cont in c:
        if cont == 'new_world' or cont == 'island_check_provinces' or cont == 'antarctica':
            c[cont] = []

    region = {}
    superregion = {}
    cont = {}

    get_provgroup(r, region)
    get_provgroup(s, superregion)
    get_provgroup(c, cont)
        
    with open(get_file_path("provincegroup.txt", path), encoding='ISO-8859-1') as ff:
        t = ff.read()
        t = t[:t.find('portgroup')].rstrip('\n\t ') + '\n\n'
        portgroup = 'portgroup = {\n'
        i = 0
        for port in sea_prov:
            if i == 0:
                portgroup += '\t'
            portgroup += '%d ' % port
            i += 1
            if i == 20:
                i = 0
                portgroup += '\n'
        portgroup += '\n}\n\n'

        regiongroup, regionpart = calc_provgroup(region, 'region')
        srgroup, srpart = calc_provgroup(superregion, 'sr')
        contgroup, contpart = calc_provgroup(cont, 'cont')
        contregion = calc_partgroup(cont, region, 'cont', 'region')
        
        with open(get_file_path("provincegroup.txt", path), 'w', encoding='ISO-8859-1') as fff:
            fff.write('%s%s%s%s%s%s%s%s' % (t, portgroup, regiongroup, srgroup, contgroup, srpart, contpart, contregion))

def province_stats(path="", compute_from_map=True, prov_per_event=500):
    comment = """namespace = distance_calc
# Event to set the size (in pixels)  and coordinates of all provinces as variables;
# also save the square root of the size as an approximation of distance and travel times;
# also save all river_connections as province_flags ("river_province" and "river_to_####")"""

    default_map = parse_file(get_file_path("default.map", path))
    positions = parse_file(get_file_path("positions.txt", path))
    climate = parse_file(get_file_path("climate.txt", path))

    provnumber = int(default_map["max_provinces"])
    provcolor = {}
    with open(get_file_path("definition.csv", path), 'rb') as f:
        lines = f.readlines()
        for line in lines[1:]:
            l = line.decode("latin-1").split(";")
            provcolor[int(l[0])] = (int(l[1]), int(l[2]), int(l[3]))

    mapimage = Image.open(get_file_path("provinces.bmp", path))
    colorsize = {rgb: count for count, rgb in mapimage.getcolors(256**3)}

    coordToProv = SetCoordToProv(
        Image.open(get_file_path('provinces.bmp', path)),
        SetColorToProv(open(get_file_path('definition.csv', path), 'rb'))
    )

    provinces = [p for p in range(1, provnumber) if (str(p) not in default_map["only_used_for_random"])]
    land_provinces = [p for p in provinces if (str(p) not in default_map["sea_starts"]) and
                      (str(p) not in default_map["lakes"])]
    wasteland = [int(prov) for prov in climate['impassable']]
    sea_provinces = [p for p in provinces if (str(p) in default_map["sea_starts"] and (not str(p) in wasteland) and (str(p) not in default_map["lakes"]))]
    sea_set = set(sea_provinces)
    waste_set = set(wasteland)
    valid_climate_provs = set(land_provinces) - waste_set

    soilLst = [[0, 0] for _ in range(provnumber + 1)]
    heatAvgLst = [[0, 0] for _ in range(provnumber + 1)]
    heatDailyLst = [[0, 0] for _ in range(provnumber + 1)]
    heatSeasonalLst = [[0, 0] for _ in range(provnumber + 1)]
    rainLst = [[0, 0] for _ in range(provnumber + 1)]
    inunLst = [[0, 0] for _ in range(provnumber + 1)]

    with Image.open(get_file_path('soil.png', path)) as img:
        for y in range(img.height):
            for x in range(img.width):
                prov = coordToProv.get((x, y), -1)
                if prov in valid_climate_provs:
                    pxl = img.getpixel((x, y))
                    soilLst[prov][0] += pxl / 7
                    soilLst[prov][1] += 1

    img = Image.open(get_file_path('AverageRange.png', path))
    rgb2temp = {}
    for x in range(0, 1248):
        rgb2temp[img.getpixel((x, 36))] = x * 51 / 1248 - 20
    rgbs = list(rgb2temp.keys())

    with Image.open(get_file_path('AvgTemp.png', path)) as img:
        for y in range(img.height):
            for x in range(img.width):
                prov = coordToProv.get((x, y), -1)
                if prov in valid_climate_provs:
                    pxl = img.getpixel((x, y))
                    if pxl in rgb2temp:
                        heatAvgLst[prov][0] += rgb2temp[pxl]
                        heatAvgLst[prov][1] += 1
                    elif pxl != (0, 0, 0):
                        mn = [(rgb[0] - pxl[0])**2 + (rgb[1] - pxl[1])**2 + (rgb[2] - pxl[2])**2 for rgb in rgbs]
                        closest = rgbs[mn.index(min(mn))]
                        heatAvgLst[prov][0] += rgb2temp[closest]
                        heatAvgLst[prov][1] += 1

    img = Image.open(get_file_path('DailyRange.png', path))
    rgb2temp2 = {}
    for x in range(0, 2004):
        rgb2temp2[img.getpixel((x, 36))] = x * 20 / 2004
    rgbs2 = list(rgb2temp2.keys())

    with Image.open(get_file_path('DailyTemp.png', path)) as img:
        for y in range(img.height):
            for x in range(img.width):
                prov = coordToProv.get((x, y), -1)
                if prov in valid_climate_provs:
                    pxl = img.getpixel((x, y))
                    if pxl in rgb2temp2:
                        heatDailyLst[prov][0] += rgb2temp2[pxl]
                        heatDailyLst[prov][1] += 1
                    elif pxl != (0, 0, 0):
                        mn = [(rgb[0] - pxl[0])**2 + (rgb[1] - pxl[1])**2 + (rgb[2] - pxl[2])**2 for rgb in rgbs2]
                        closest = rgbs2[mn.index(min(mn))]
                        heatDailyLst[prov][0] += rgb2temp2[closest]
                        heatDailyLst[prov][1] += 1

    img = Image.open(get_file_path('SeasonalRange.png', path))
    rgb2temp3 = {}
    for x in range(0, 2061):
        rgb2temp3[img.getpixel((x, 36))] = x * 58 / 2061
    rgbs3 = list(rgb2temp3.keys())

    with Image.open(get_file_path('SeasonalTemp.png', path)) as img:
        for y in range(img.height):
            for x in range(img.width):
                prov = coordToProv.get((x, y), -1)
                if prov in valid_climate_provs:
                    pxl = img.getpixel((x, y))
                    if pxl in rgb2temp3:
                        heatSeasonalLst[prov][0] += rgb2temp3[pxl]
                        heatSeasonalLst[prov][1] += 1
                    elif pxl != (0, 0, 0):
                        mn = [(rgb[0] - pxl[0])**2 + (rgb[1] - pxl[1])**2 + (rgb[2] - pxl[2])**2 for rgb in rgbs3]
                        closest = rgbs3[mn.index(min(mn))]
                        heatSeasonalLst[prov][0] += rgb2temp3[closest]
                        heatSeasonalLst[prov][1] += 1

    img = Image.open(get_file_path('RainfallScale_simple.png', path))
    rgb2temp4 = {}
    for x in range(26, 1518):
        rgb2temp4[img.getpixel((x, 124))] = (x - 26) / 1491
    rgbs4 = list(rgb2temp4.keys())

    with Image.open(get_file_path('Rainfall_simple.png', path)) as img:
        for y in range(img.height):
            for x in range(img.width):
                prov = coordToProv.get((x, y), -1)
                if prov in valid_climate_provs:
                    pxl = img.getpixel((x, y))
                    if pxl in rgb2temp4:
                        rainLst[prov][0] += rgb2temp4[pxl]
                        rainLst[prov][1] += 1
                    elif pxl != (0, 0, 0):
                        mn = [(rgb[0] - pxl[0])**2 + (rgb[1] - pxl[1])**2 + (rgb[2] - pxl[2])**2 for rgb in rgbs4]
                        closest = rgbs4[mn.index(min(mn))]
                        rainLst[prov][0] += rgb2temp4[closest]
                        rainLst[prov][1] += 1

    with Image.open(get_file_path('inundation.png', path)) as img:
        for y in range(img.height):
            for x in range(img.width):
                prov = coordToProv.get((x, y), -1)
                if prov in valid_climate_provs:
                    pxl = img.getpixel((x, y))
                    if pxl == 3:
                        inunLst[prov][0] += 1.5
                    elif pxl == 2:
                        inunLst[prov][0] += 1.5
                    elif pxl == 1:
                        inunLst[prov][0] += 1
                    inunLst[prov][1] += 1

    for lst in (soilLst, heatAvgLst, heatSeasonalLst, heatDailyLst, rainLst, inunLst):
        for i, val in enumerate(lst):
            if val[1] > 0:
                lst[i] = val[0] / val[1]
            else:
                lst[i] = 0

    if compute_from_map:
        colorprov = {rgb: prov for prov, rgb in provcolor.items()}
        # Используем .get() для неизвестных цветов, чтобы избежать KeyError
        provmap = np.array([colorprov.get(rgb, -1) for rgb in mapimage.getdata()]).reshape((mapimage.height, mapimage.width))
        distortionmap = map_distortion(mapimage.height, mapimage.width)

    # (остальная часть без изменений)
    provinces = [p for p in range(1, provnumber) if (str(p) not in default_map["only_used_for_random"])]
    land_provinces = [p for p in provinces if (str(p) not in default_map["sea_starts"]) and
                      (str(p) not in default_map["lakes"])]
    positions_d = { prov:(float(positions[str(prov)]['position'][0]), float(positions[str(prov)]['position'][1]),
                          float(positions[str(prov)]['position'][6]), float(positions[str(prov)]['position'][7]))
                       for prov in land_provinces }
    wasteland = [int(prov) for prov in climate['impassable']]
    sea_provinces = [p for p in provinces if (str(p) in default_map["sea_starts"] and (not str(p) in wasteland) and (str(p) not in default_map["lakes"]))]
    filtered_provs = [p for p in provinces if (str(p) not in climate['impassable']) and (str(p) not in default_map["lakes"])]

    s = ""
    text = comment
    latitude = longitude = 0
    stats = []
    for i, prov in enumerate(filtered_provs):
        if compute_from_map:
            provmask = provmap == prov
            size = distortionmap[provmask].sum()
            try:
                latitudes = provmask.sum(axis=1)
                latitude = float(np.average(np.arange(len(latitudes)), weights=latitudes))
                longitudes = provmask.sum(axis=0)
                longitude = float(np.average(np.arange(len(longitudes)), weights=longitudes))
            except ZeroDivisionError:
                latitude = longitude = 0
        else:
            try:
                color = provcolor[prov]
                size = colorsize[color]
                pos = positions[str(prov)]["position"]
                longitude = float(pos[0])
                latitude  = float(pos[1])
            except KeyError:
                size = 0
                latitude = longitude = 0

        coords = port = portdist = seazone = soil = heatAvg = heatSeasonal = heatDaily = rain = inun = ""
        prov_id = " set_key = { lhs = ID_Prov value =%4d }" % (prov)
        if prov in land_provinces:
            coords = " set_key = { lhs = Coord_X value = %.3f } set_key = { lhs = Coord_Y value = %.3f }" % (positions_d[prov][0], positions_d[prov][1])
            port = " set_key = { lhs = Coord_PortX value = %.3f } set_key = { lhs = Coord_PortY value = %.3f }" % (positions_d[prov][2], positions_d[prov][3])
            portdist = " set_key = { lhs = Land_PPort value = %.3f }" % math.sqrt((positions_d[prov][0] - positions_d[prov][2])**2 + (positions_d[prov][1] - positions_d[prov][3])**2)
            soil = ' set_key = { lhs = Land_Soil value = %.3f }' % soilLst[prov]
            heatAvg = ' set_key = { lhs = Land_AvgTemp value = %.3f }' % heatAvgLst[prov]
            heatSeasonal = ' set_key = { lhs = Land_SeasonalTemp value = %.3f }' % heatSeasonalLst[prov]
            heatDaily = ' set_key = { lhs = Land_DailyTemp value = %.3f }' % heatDailyLst[prov]
            rain = ' set_key = { lhs = Land_Rain value = %.3f }' % rainLst[prov]
            inun = ' set_key = { lhs = Land_Inundation value = %.3f }' % inunLst[prov]
        elif str(prov) in default_map["sea_starts"]:
            seazone = " set_key = { lhs = Coord_SeaX value = %.3f } set_key = { lhs = Coord_SeaY value = %.3f }" % (longitude, mapimage.height - latitude)

        stats.append([prov, size, latitude, longitude])
        sizes = " set_key = { lhs = Land_PSize value = %6d } set_key = { lhs = Land_PRad value = %.3f }" % (max(1, size), max(0.001, (size/3.1415)**0.5))

        s += "\n\t\t%4d = {%s%s%s%s%s%s%s%s%s%s%s%s  }" % (prov, prov_id, coords, port, portdist, seazone, sizes, soil, heatAvg, heatSeasonal, heatDaily, rain, inun)

        if (i % prov_per_event == prov_per_event - 1) or i == len(filtered_provs) - 1:
            eventid = int(i / prov_per_event) + 1
            if i < len(filtered_provs) - 1:
                s += "\n\t\tcountry_event = { id = distance_calc.%d }" % (eventid + 1)
            text += event_structure % (eventid, s)
            s = ""

    add_provgroup(path, sea_provinces)
    return text, stats


north = 71.74
south = -58.7
equator = 1357

def map_distortion(height, width):
    from numpy import arange, repeat, cos, tan, arctan, pi
    def braun(phi):
        return 2. * tan(phi/2.)
    def braunReverse(y):
        return 2. * arctan(y/2.)
    scale = (braun(north / 180. * pi) - braun(south / 180. * pi)) / height
    y = (equator - arange(height)) * scale
    phi = braunReverse(y)
    distortion = cos(phi) * cos(phi)
    return repeat(distortion.reshape((1, -1)), width, axis=0).T


if __name__ == "__main__":
    try:
        import winsound
        path = ""
        events_dir = os.path.join(path, "events")
        os.makedirs(events_dir, exist_ok=True)
        out_file = os.path.join(events_dir, "00-Province_Setup.txt")
        with open(out_file, "w", encoding="utf-8") as f:
            text, stats = province_stats(path=path, compute_from_map=True, prov_per_event=500)
            f.write(text)
        winsound.Beep(440, 500)
        winsound.Beep(440, 500)
        sys.stdout.write("Finished")
    except Exception as e:
        import traceback
        traceback.print_exc()
        input("Нажмите Enter, чтобы закрыть...")