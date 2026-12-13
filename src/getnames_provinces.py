#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import os

def find_file(filename, root='.'):
    for dirpath, dirnames, filenames in os.walk(root):
        if filename in filenames:
            return os.path.join(dirpath, filename)
    return None

def parse_eu4_blocks(filepath):
    if not filepath or not os.path.exists(filepath):
        print(f"⚠️ Файл не найден: {filepath}")
        return {}

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    content = re.sub(r'#.*?$', '', content, flags=re.MULTILINE)
    content = re.sub(r'//.*?$', '', content, flags=re.MULTILINE)

    pattern = r'([a-zA-Z0-9_\-]+)\s*=\s*\{([^}]*)\}'
    matches = re.findall(pattern, content, re.DOTALL)

    result = {}
    for key, body in matches:
        items = re.findall(r'[a-zA-Z0-9_\-]+', body)
        result[key.strip()] = items

    return result

def parse_province_names(localisation_file):
    names = {}
    if not localisation_file or not os.path.exists(localisation_file):
        print(f"⚠️ Файл локализации не найден: {localisation_file}")
        return names

    with open(localisation_file, 'r', encoding='utf-8-sig') as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip()
        if not line or line.startswith('#') or line.startswith('//'):
            continue
        match = re.match(r'PROV(\d+):\d+\s+"([^"]*)"', line)
        if match:
            prov_id = int(match.group(1))
            name = match.group(2).strip()
            if name:
                names[prov_id] = name

    print(f"📊 Найдено названий провинций в локализации: {len(names)}")
    return names

def main():
    print("🔍 Поиск файлов в текущей папке и подпапках...")

    area_file = find_file('area.txt')
    region_file = find_file('region.txt')
    superregion_file = find_file('superregion.txt')
    loc_file = find_file('zzz_prov_names_l_english.yml')
    if not loc_file:
        loc_file = find_file('prov_names_l_english.yml')

    if not area_file:
        print("❌ Не найден area.txt")
        return
    if not region_file:
        print("❌ Не найден region.txt")
        return
    if not superregion_file:
        print("❌ Не найден superregion.txt")
        return
    if not loc_file:
        print("❌ Не найден файл локализации")
        return

    print(f"   Area файл: {area_file}")
    print(f"   Region файл: {region_file}")
    print(f"   Superregion файл: {superregion_file}")
    print(f"   Локализация: {loc_file}")

    area_data = parse_eu4_blocks(area_file)
    region_data = parse_eu4_blocks(region_file)
    superregion_data = parse_eu4_blocks(superregion_file)
    province_names = parse_province_names(loc_file)

    print(f"   Областей (area): {len(area_data)}")
    print(f"   Регионов (region): {len(region_data)}")
    print(f"   Суперрегионов: {len(superregion_data)}")
    print(f"   Названий провинций (загружено в словарь): {len(province_names)}")

    region_to_areas = {region: areas for region, areas in region_data.items()}
    area_to_provinces = {}
    for area, provs in area_data.items():
        numeric = [p for p in provs if p.isdigit()]
        if numeric:
            area_to_provinces[area] = numeric

    superregion_provinces = {}
    for superregion, regions in superregion_data.items():
        provinces = set()
        for region in regions:
            if region in region_to_areas:
                for area in region_to_areas[region]:
                    if area in area_to_provinces:
                        provinces.update(area_to_provinces[area])
        if provinces:
            superregion_provinces[superregion] = sorted(provinces, key=int)

    # Отладка для france_superregion (можно закомментировать позже)
    target = 'france_superregion'
    if target in superregion_provinces:
        print(f"\n🔍 Отладка для {target}:")
        provs = superregion_provinces[target]
        print(f"  Всего провинций: {len(provs)}")
        print(f"  Первые 10 ID: {provs[:10]}")
        found = 0
        for pid in provs[:20]:
            # Преобразуем строку в int для проверки
            if int(pid) in province_names:
                found += 1
                print(f"    ✅ {pid} -> '{province_names[int(pid)]}'")
            else:
                print(f"    ❌ {pid} -> НЕ НАЙДЕН в словаре!")
        print(f"  Найдено в словаре: {found} из 20")

    if not superregion_provinces:
        print("⚠️ Нет ни одного суперрегиона с провинциями.")
        return

    out_file = 'provinces_by_superregion_with_names.txt'
    with open(out_file, 'w', encoding='utf-8') as f:
        for superregion, prov_ids in superregion_provinces.items():
            f.write('#' * 80 + '\n')
            f.write(f'# {superregion} ({len(prov_ids)} провинций)\n')
            f.write('#' * 80 + '\n')

            for prov_id in prov_ids:
                # Преобразуем строку в int для поиска в словаре
                name = province_names.get(int(prov_id), '')
                if name:
                    f.write(f'{prov_id} = "{name}"\n')
                else:
                    f.write(f'{prov_id} = "Province {prov_id}"\n')
            f.write('\n')

    print(f"✅ Готово! Результат в файле: {out_file}")

if __name__ == '__main__':
    main()