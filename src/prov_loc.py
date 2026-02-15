#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import glob

# ========== НАСТРОЙКИ (измените, если нужно) ==========
# Имя файла локализации с названиями провинций
LOC_FILE_NAME = 'prov_names_l_english.yml'

# Префикс ключа провинции (обычно "PROV")
KEY_PREFIX = 'PROV'

# Суффикс для очищенного файла (будет создан рядом с исходным)
OUTPUT_SUFFIX = '_clean.yml'
# =====================================================

def find_history_folder():
    """Ищет папку history/provinces начиная с папки скрипта."""
    start_dir = os.path.dirname(os.path.abspath(__file__))
    # Сначала проверим прямо в папке скрипта
    direct = os.path.join(start_dir, 'history', 'provinces')
    if os.path.isdir(direct):
        return direct
    # Иначе рекурсивный поиск
    candidates = glob.glob(os.path.join(start_dir, '**', 'history', 'provinces'), recursive=True)
    return candidates[0] if candidates else None

def find_loc_file():
    """Ищет файл локализации с именем LOC_FILE_NAME."""
    start_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = glob.glob(os.path.join(start_dir, '**', LOC_FILE_NAME), recursive=True)
    return candidates[0] if candidates else None

def extract_ids_from_history(history_path):
    """Извлекает ID провинций из имён файлов в папке history/provinces."""
    ids = set()
    pattern = re.compile(r'^(\d+)')  # число в начале имени файла
    for filepath in glob.glob(os.path.join(history_path, '*.txt')):
        basename = os.path.basename(filepath)
        match = pattern.match(basename)
        if match:
            ids.add(int(match.group(1)))
    return ids

def main():
    print("=== Удаление неиспользуемых названий провинций EU4 ===\n")

    # 1. Ищем папку history/provinces
    hist_path = find_history_folder()
    if not hist_path:
        print("❌ Не найдена папка history/provinces!")
        print("   Убедитесь, что скрипт лежит в папке мода.")
        return
    print(f"✅ Папка истории: {hist_path}")

    # 2. Собираем ID из файлов истории
    ids = extract_ids_from_history(hist_path)
    if not ids:
        print("❌ В папке истории нет файлов с ID!")
        return
    print(f"✅ Найдено провинций в истории: {len(ids)}")
    print(f"   Диапазон ID: {min(ids)} – {max(ids)}")

    # 3. Ищем файл локализации
    loc_path = find_loc_file()
    if not loc_path:
        print(f"❌ Не найден файл {LOC_FILE_NAME}!")
        return
    print(f"✅ Файл локализации: {loc_path}")

    # 4. Читаем исходный файл локализации
    with open(loc_path, 'r', encoding='utf-8-sig') as f:
        lines = f.readlines()

    # 5. Регулярное выражение для поиска ID в строке провинции.
    #    Ищем: пробелы в начале, затем PREFIX, затем цифры, затем двоеточие.
    #    Группа 1 — это ID.
    prov_pattern = re.compile(r'^\s*' + re.escape(KEY_PREFIX) + r'(\d+)\s*:')

    used_lines = []
    removed_count = 0
    kept_count = 0

    for line in lines:
        # Пытаемся найти ID провинции в строке
        match = prov_pattern.match(line)
        if match:
            prov_id = int(match.group(1))
            if prov_id in ids:
                # Используемая провинция — оставляем
                used_lines.append(line)
                kept_count += 1
            else:
                # Неиспользуемая — пропускаем
                removed_count += 1
        else:
            # Не похоже на строку с провинцией — оставляем (комментарий, пустая строка, l_english: и т.д.)
            used_lines.append(line)

    # 6. Запись результата в новый файл
    out_path = loc_path.replace('.yml', OUTPUT_SUFFIX)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.writelines(used_lines)

    print(f"\n💾 Создан очищенный файл: {out_path}")
    print(f"   Оставлено строк с провинциями: {kept_count}")
    print(f"   Удалено строк с провинциями: {removed_count}")
    print("\n✅ Готово! Исходный файл не изменён.")

if __name__ == '__main__':
    main()