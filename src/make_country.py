#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import sys

def parse_section(lines, start_idx, section_name):
    """Извлекает содержимое секции из списка строк."""
    for i in range(start_idx, len(lines)):
        stripped = lines[i].strip()
        if stripped.startswith(section_name):
            if re.match(rf'^{section_name}\s*=', stripped):
                brace_pos = stripped.find('{')
                if brace_pos == -1:
                    continue
                content_lines = []
                brace_count = 0
                j = i
                while j < len(lines):
                    line = lines[j]
                    if j == i:
                        start = line.find('{')
                        if start != -1:
                            line = line[start:]
                        else:
                            line = ''
                    content_lines.append(line)
                    brace_count += line.count('{') - line.count('}')
                    if brace_count == 0:
                        break
                    j += 1
                return (''.join(content_lines).strip(), j)
    return (None, start_idx)

def extract_graphical_culture(lines):
    """Извлекает graphical_culture из строк файла."""
    for line in lines:
        match = re.search(r'graphical_culture\s*=\s*"([^"]+)"', line)
        if match:
            return match.group(1)
    return "westerngfx"  # значение по умолчанию

def read_country_file(mod_path, country_name):
    """Читает файл страны из папки common/countries мода."""
    file_path = os.path.join(mod_path, "common", "countries", f"{country_name}.txt")
    if not os.path.isfile(file_path):
        return None
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.readlines()

def merge_sections(sections):
    """Объединяет несколько секций (каждая секция — строка с содержимым)."""
    merged = ""
    for sec in sections:
        if sec:
            merged += sec + "\n"
    return merged

def create_file_with_utf8_bom(path, content):
    """Создаёт файл с кодировкой UTF-8-BOM (для локализации)."""
    with open(path, 'w', encoding='utf-8-sig') as f:
        f.write(content)

def main():
    print("=== EU4 Country Creator (Mod-Only) ===\n")

    # 1. Определяем корень мода как текущую директорию (где лежит скрипт)
    mod_path = os.getcwd()
    print(f"Корень мода (текущая папка): {mod_path}")

    # Проверяем наличие обязательных подпапок (common, history, localisation)
    # Если их нет, создадим позже, но предупредим
    if not os.path.isdir(os.path.join(mod_path, "common")):
        print("Внимание: папка 'common' не найдена в корне мода. Она будет создана при необходимости.")
    if not os.path.isdir(os.path.join(mod_path, "common", "countries")):
        print("Внимание: папка 'common/countries' не найдена. Она будет создана.")

    # 2. Тег новой страны
    tag = input("Введите тег страны (3 заглавные буквы, например ATH): ").strip().upper()
    if not re.match(r'^[A-Z]{3}$', tag):
        print("Ошибка: тег должен состоять из 3 заглавных букв.")
        sys.exit(1)

    # 3. Название страны
    name = input("Введите название страны: ").strip()
    if not name:
        print("Ошибка: название не может быть пустым.")
        sys.exit(1)

    # 4. Цвет
    color_input = input("Введите цвет в формате R G B (0-255, через пробел): ").strip()
    try:
        r, g, b = map(int, color_input.split())
        if not (0 <= r <= 255 and 0 <= g <= 255 and 0 <= b <= 255):
            raise ValueError
    except:
        print("Ошибка: цвет должен быть тремя числами от 0 до 255, разделёнными пробелами.")
        sys.exit(1)

    # 5. Страны-доноры
    donors_input = input("Введите имена стран-доноров через запятую (например, Athens, Thessalia, Morea): ").strip()
    donors = [d.strip() for d in donors_input.split(',') if d.strip()]
    if not donors:
        print("Ошибка: не указано ни одной страны-донора.")
        sys.exit(1)

    # 6. Чтение файлов доноров из папки common/countries мода
    all_country_data = []
    graphical_cultures = []
    sections_to_extract = [
        'leader_names', 'admiral_names', 'conqueror_names',
        'explorer_names', 'army_names', 'fleet_names', 'monarch_names'
    ]

    for donor in donors:
        print(f"Чтение {donor}...")
        lines = read_country_file(mod_path, donor)
        if lines is None:
            print(f"Предупреждение: файл для {donor} не найден в common/countries, пропускаем.")
            continue
        # Извлекаем графическую культуру
        gc = extract_graphical_culture(lines)
        if gc:
            graphical_cultures.append(gc)
        # Извлекаем секции
        donor_sections = {}
        idx = 0
        for sec in sections_to_extract:
            content, idx = parse_section(lines, idx, sec)
            if content:
                donor_sections[sec] = content
        all_country_data.append(donor_sections)

    if not all_country_data:
        print("Ошибка: не удалось прочитать ни одного файла-донора.")
        sys.exit(1)

    # 7. Объединение данных
    merged_sections = {sec: [] for sec in sections_to_extract}
    for donor_data in all_country_data:
        for sec in sections_to_extract:
            if sec in donor_data:
                merged_sections[sec].append(donor_data[sec])

    # Выбираем графическую культуру (берём первую найденную)
    graphical_culture = graphical_cultures[0] if graphical_cultures else "westerngfx"

    # Формируем итоговое содержимое common/countries/[TAG].txt
    country_content = f"color = {{ {r} {g} {b} }}\n"
    country_content += f"graphical_culture = \"{graphical_culture}\"\n\n"
    for sec in sections_to_extract:
        if merged_sections[sec]:
            country_content += f"# Combined from: {', '.join(donors)}\n"
            country_content += merge_sections(merged_sections[sec])
            country_content += "\n\n"

    # 8. Создание структуры папок (если нужно)
    os.makedirs(os.path.join(mod_path, "common", "countries"), exist_ok=True)
    os.makedirs(os.path.join(mod_path, "common", "country_tags"), exist_ok=True)
    os.makedirs(os.path.join(mod_path, "localisation"), exist_ok=True)
    os.makedirs(os.path.join(mod_path, "history", "countries"), exist_ok=True)

    # Запись common/countries/[TAG].txt
    country_file = os.path.join(mod_path, "common", "countries", f"{tag}.txt")
    with open(country_file, 'w', encoding='utf-8') as f:
        f.write(country_content)
    print(f"[OK] Создан файл: {country_file}")

    # Запись common/country_tags/zz_[TAG].txt
    tag_file = os.path.join(mod_path, "common", "country_tags", f"zz_{tag}.txt")
    with open(tag_file, 'w', encoding='utf-8') as f:
        f.write(f'{tag} = "countries/{tag}.txt"\n')
    print(f"[OK] Создан файл: {tag_file}")

    # Локализация
    adj = f"{name}ian"  # простое прилагательное, можно будет заменить
    loc_content = f"""l_english:
 {tag}:0 "{name}"
 {tag}_ADJ:0 "{adj}"
"""
    loc_file = os.path.join(mod_path, "localisation", f"{tag.lower()}_l_english.yml")
    create_file_with_utf8_bom(loc_file, loc_content)
    print(f"[OK] Создан файл: {loc_file}")

    # История страны (базовый шаблон)
    capital_input = input("Введите ID столичной провинции (целое число, Enter чтобы пропустить): ").strip()
    capital_str = f"capital = {capital_input}" if capital_input.isdigit() else "# capital = <province_id>"

    history_content = f"""# {name}
{capital_str}
religion = catholic
culture = english
technology_group = western
government = monarchy

# Пример исторического правителя
add_historical_leader = {{
    name = "Ruler Name"
    monarch = yes
    admiral = no
    conqueror = no
    explorer = no
    diplomat = no
    # military = 3, etc.
}}
"""
    safe_name = name.replace(' ', '_')
    history_filename = f"{tag} - {safe_name}.txt"
    history_file = os.path.join(mod_path, "history", "countries", history_filename)
    with open(history_file, 'w', encoding='utf-8') as f:
        f.write(history_content)
    print(f"[OK] Создан файл: {history_file}")

    print("\n=== Готово! Страна успешно создана. ===")
    print("Не забудьте:")
    print("- Добавить провинции в history/provinces (установить owner и controller).")
    print("- При необходимости настроить стартовые данные (историю, правителей).")
    print("- В файле локализации заменить прилагательное, если нужно.")
    print(f"- Убедитесь, что в common/countries есть файлы-доноры: {', '.join(donors)}")

if __name__ == "__main__":
    main()