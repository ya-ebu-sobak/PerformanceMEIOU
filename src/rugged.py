from PIL import Image
import numpy as np
import scipy.stats
import sys
import os

# Вспомогательные функции (такие же, как в provsize)
def get_file_path(filename, base_path=""):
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
    for i, sss in enumerate(ss):
        if i % 2 == 0:
            sss = sss.replace("=", " = ").replace("{", " { ").replace("}", " } ")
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
    stack = [(d, "")]
    tokens = []
    key = ""
    with open(fn, "rb") as f:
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
                stack.append((dd, key))
                key = ""
            elif token == "}":
                if len(stack[-1][0]):
                    update(stack.pop()[0], [(n, n) for n in names])
                else:
                    k = stack.pop()[1]
                    stack[-1][0][k] = []
                    update(stack[-1][0], [(k, n) for n in names])
                names = []
            else:
                names.append(token)
                if key:
                    update(stack[-1][0], {key: names.pop()})
                    key = ""
    return d

if __name__ == '__main__':
    try:
        path = ""

        # Читаем необходимые файлы
        default_map = parse_file(get_file_path('default.map', path))
        climate = parse_file(get_file_path('climate.txt', path))

        provcolor = {}
        with open(get_file_path('definition.csv', path), 'rb') as f:
            for line in f.readlines()[1:]:
                l = line.decode("latin-1").split(';')
                provcolor[(int(l[1]), int(l[2]), int(l[3]))] = int(l[0])

        provnumber = int(default_map["max_provinces"])
        provinces = [p for p in range(1, provnumber) if (str(p) not in default_map["only_used_for_random"])]
        land_provinces = set(p for p in provinces if (str(p) not in default_map["sea_starts"]) and
                             (str(p) not in default_map["lakes"]) and (str(p) not in climate['impassable']))

        # Открываем изображения
        imgs = {}
        imgs['prov'] = Image.open(get_file_path('provinces.bmp', path))
        # ⚠️ Читаем СТАРУЮ карту высот (переименованную) для расчёта rugged
        imgs['height'] = Image.open(get_file_path('heightmap_rugged.bmp', path))

        arrs = {}
        arrs['prov'] = np.array(imgs['prov'], dtype='int16')
        arrs['height'] = np.array(imgs['height'], dtype='int16')

        # --- Создание маски моря (sea.bmp) если нет ---
        sea_file = get_file_path('sea.bmp', path)
        if not os.path.exists(sea_file):
            print("Создаю sea.bmp...")
            mask = np.zeros(arrs['prov'].shape[:-1], dtype=bool)
            sea_colors = set()
            for color, prov in provcolor.items():
                if prov in default_map['sea_starts'] or prov in default_map['lakes']:
                    sea_colors.add(color)
            for y in range(mask.shape[0]):
                for x in range(mask.shape[1]):
                    pixel_color = tuple(arrs['prov'][y][x])
                    if pixel_color in sea_colors:
                        mask[y][x] = True
            Image.fromarray((mask.astype(np.uint8)) * 255, 'L').save(sea_file)
            arrs['sea'] = mask
        else:
            print("Загружаю существующий sea.bmp...")
            t = Image.open(sea_file)
            arrs['sea'] = np.array(t, dtype=bool)

        # --- Расчёт ruggedness ---
        print("Вычисляю ruggedness по старой карте высот...")
        shifts = [(s, a) for a in [0, 1, (0, 1)] for s in [-1, 1]] + [((-1, 1), (0, 1)), ((1, -1), (0, 1))]
        shifted = [np.roll(arrs['height'], sh[0], sh[1]) for sh in shifts]
        diffs = [np.abs(arrs['height'] - sh) for sh in shifted]
        diffs = np.array(diffs, dtype='float32')
        diffs *= np.sqrt(diffs)
        diffs[4:, :, :] *= np.sqrt(2)
        rugged_raw = np.sum(diffs, axis=0)
        max_val = np.max(rugged_raw)
        if max_val > 0:
            rugged_raw = rugged_raw / max_val * 255
        else:
            rugged_raw = np.zeros_like(rugged_raw)

        height_norm = arrs['height'].astype('float32')
        if np.max(height_norm) > 0:
            height_norm = height_norm / np.max(height_norm) * 255
        else:
            height_norm = np.zeros_like(height_norm)

        with np.errstate(divide='ignore', invalid='ignore'):
            hmean = scipy.stats.hmean([rugged_raw, height_norm], axis=0)
            hmean = np.nan_to_num(hmean, nan=0.0, posinf=0.0)

        max_hmean = np.max(hmean)
        if max_hmean > 0:
            hmean = np.clip(hmean, 0, max_hmean * 0.5)
            hmean = hmean / (max_hmean * 0.5) * 255
        else:
            hmean = np.zeros_like(hmean)

        rugged_final = hmean.astype(np.uint8)
        imgs['rugged'] = Image.fromarray(rugged_final, 'L')
        arrs['rugged'] = rugged_final
        imgs['rugged'].save(get_file_path('out.bmp', path))  # визуализация (необязательно)

        # --- Сбор статистики по провинциям ---
        print("Собираю статистику по провинциям...")
        rugged_stats = {}
        for y in range(arrs['prov'].shape[0]):
            for x in range(arrs['prov'].shape[1]):
                if not arrs['sea'][y][x]:
                    pixel_color = tuple(arrs['prov'][y][x])
                    prov = provcolor.get(pixel_color)
                    if prov is not None:
                        val = arrs['rugged'][y][x]
                        if prov in rugged_stats:
                            rugged_stats[prov][0] += val
                            rugged_stats[prov][1] += 1
                        else:
                            rugged_stats[prov] = [val, 1]

        # Формируем строки для скриптового эффекта
        lines = []
        for prov in land_provinces:
            if prov in rugged_stats:
                avg = rugged_stats[prov][0] / rugged_stats[prov][1]
                percent = min(100, avg / 255 * 100)
                lines.append(f'    {prov} = {{ set_key = {{ lhs = Land_Rugged value = {percent:.3f} }} }}')
            else:
                lines.append(f'    {prov} = {{ set_key = {{ lhs = Land_Rugged value = 1 }} }}')

        # ✅ ПРАВИЛЬНЫЙ ПУТЬ: common/scripted_effects
        scripted_effects_dir = os.path.join(path, "common", "scripted_effects")
        os.makedirs(scripted_effects_dir, exist_ok=True)

        # Записываем файл SYS-Rugged.txt
        output_file = os.path.join(scripted_effects_dir, "SYS-Rugged.txt")
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("SYS_SetRugged = {\n")
            f.write("\n".join(lines))
            f.write("\n}")

        print(f"Готово! Файл создан: {output_file}")

    except Exception as e:
        import traceback
        traceback.print_exc()
        input("Нажмите Enter, чтобы закрыть...")