import re
import os
import sys
from collections import defaultdict

def parse_areas_file(filename):
    province_to_areas = defaultdict(list)
    with open(filename, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line or line.startswith('#'):
            i += 1
            continue
        match = re.match(r'^([a-zA-Z_0-9]+)\s*=\s*\{$', line)
        if match:
            area_name = match.group(1)
            i += 1
            ids = []
            while i < len(lines):
                subline = lines[i].strip()
                if subline.startswith('#'):
                    i += 1
                    continue
                if subline == '}':
                    break
                found = re.findall(r'\b\d+\b', subline)
                if found:
                    ids.extend(found)
                i += 1
            for pid in ids:
                province_to_areas[pid].append(area_name)
        else:
            i += 1
    return province_to_areas

def main():
    # Если аргумент не передан, ищем файл areas.txt в текущей папке
    if len(sys.argv) < 2:
        default_file = 'area.txt'
        if os.path.exists(default_file):
            filename = default_file
            print(f"Файл не указан, использую по умолчанию: {default_file}")
        else:
            print("Ошибка: не указан файл и файл areas.txt не найден в текущей папке.")
            input("Нажмите Enter, чтобы выйти...")
            sys.exit(1)
    else:
        filename = sys.argv[1]

    province_to_areas = parse_areas_file(filename)
    duplicates = {pid: areas for pid, areas in province_to_areas.items() if len(areas) > 1}
    if not duplicates:
        print("Дубликатов не найдено.")
    else:
        print(f"Найдено {len(duplicates)} дублирующихся ID:\n")
        for pid, areas in sorted(duplicates.items(), key=lambda x: int(x[0])):
            print(f"ID {pid}: встречается в областях: {', '.join(areas)}")
    input("Нажмите Enter, чтобы выйти...")

if __name__ == '__main__':
    main()