#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import sys
from pathlib import Path

# Цветовые теги EU4 (только для заголовков)
RURAL_COLOR = "§G"
URBAN_COLOR = "§Y"
RESET = "§!"

def parse_value(val):
    """Преобразует строку с числом в процент (0.75 → 75, 1.5 → 150)."""
    if val is None:
        return 100
    try:
        f = float(val)
        return int(round(f * 100))
    except:
        return 100

def parse_prod_line(line):
    """
    Парсит одну строку вида:
    Prod_DoSophSetMax = { id = 1 type1 = Rural type2 = Agriculture ... }
    Возвращает словарь с ключами: id, type1, type2, type3, factor2, factor3.
    """
    line = line.split('#')[0].strip()
    if not line or not line.startswith('Prod_DoSophSetMax'):
        return None

    pattern = re.compile(r'(\w+)\s*=\s*([\w.]+)')
    matches = pattern.findall(line)
    if not matches:
        return None

    data = {'id': None, 'type1': None, 'type2': None, 'type3': None,
            'factor2': None, 'factor3': None}
    for key, val in matches:
        if key in data:
            data[key] = val
    if data['id'] is None:
        return None
    return data

def generate_loc_line(industry):
    """Генерирует одну строку для одной индустрии (без цвета процентов)."""
    name = industry['name']
    type2 = industry['type2']
    type3 = industry['type3']
    factor2 = industry['factor2']
    factor3 = industry['factor3']

    parts = []
    if type2:
        pct = parse_value(factor2)
        parts.append(f"{type2} {pct}%")
    if type3:
        pct = parse_value(factor3)
        parts.append(f"{type3} {pct}%")
    if not parts:
        parts.append("none")

    skill_str = ", ".join(parts)
    return f"  {name}: {skill_str}"

def build_qol1d_string(rural_industries, urban_industries):
    """
    Собирает полную строку для qol.1.d с заголовками и списками.
    Использует \\n для разделения строк (экранированный обратный слеш).
    """
    lines = []
    if rural_industries:
        lines.append(f"{RURAL_COLOR}Rural Industries{RESET}")
        for ind in rural_industries:
            lines.append(generate_loc_line(ind))
    if urban_industries:
        lines.append(f"{URBAN_COLOR}Urban Industries{RESET}")
        for ind in urban_industries:
            lines.append(generate_loc_line(ind))

    # Соединяем через "\\n", чтобы в YAML записалось как \n (два символа)
    return "\\n".join(lines)

def update_localisation_file(loc_path, new_qol1d):
    """
    Обновляет файл локализации: ищет строку qol.1.d: "..." и заменяет её.
    Если файл не существует, создаёт его с шаблоном.
    """
    # Шаблон для нового файла (если отсутствует)
    template = """l_english:
 check_skills_title: "Skills info"
 check_skills_desc: "Fires an event that shows which skills affect which industries"
 qol.1.t: "Skills Info"
 qol.1.d: "{qol1d}"
 qol.1.a: "Close"
"""

    if not loc_path.exists():
        # Создаём файл с шаблоном, подставив новую строку
        content = template.format(qol1d=new_qol1d)
        loc_path.parent.mkdir(parents=True, exist_ok=True)
        with open(loc_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Файл {loc_path} создан.")
        return

    # Читаем существующий файл
    with open(loc_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Ищем строку, начинающуюся с " qol.1.d:" (с пробелом или без)
    # Обычно в YAML отступы: " qol.1.d: \"...\""
    pattern = re.compile(r'^(\s*qol\.1\.d:\s*)"(.*)"\s*$')
    found = False
    new_lines = []
    for line in lines:
        m = pattern.match(line)
        if m:
            # Заменяем содержимое кавычек
            indent = m.group(1)  # сохраняем отступы и ключ
            new_line = f'{indent}"{new_qol1d}"\n'
            new_lines.append(new_line)
            found = True
        else:
            new_lines.append(line)

    if not found:
        # Если строка не найдена, добавляем её перед qol.1.a (или в конец)
        # Просто вставим после qol.1.t
        insert_pos = None
        for i, line in enumerate(new_lines):
            if line.strip().startswith('qol.1.t:'):
                insert_pos = i + 1
                break
        if insert_pos is not None:
            new_lines.insert(insert_pos, f' qol.1.d: "{new_qol1d}"\n')
        else:
            new_lines.append(f' qol.1.d: "{new_qol1d}"\n')

    # Записываем обратно
    with open(loc_path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    print(f"Файл {loc_path} обновлён.")

def main():
    # Пути по умолчанию
    default_prod_path = Path("common") / "scripted_effects" / "sys-prod.txt"
    default_loc_path = Path("localisation") / "industries_skills_l_english.yml"

    # Аргументы командной строки: [путь_к_sys-prod] [путь_к_локализации]
    if len(sys.argv) > 1:
        prod_path = Path(sys.argv[1])
    else:
        prod_path = default_prod_path

    if len(sys.argv) > 2:
        loc_path = Path(sys.argv[2])
    else:
        loc_path = default_loc_path

    # Проверяем наличие файла с индустриями
    if not prod_path.exists():
        print(f"Ошибка: файл {prod_path} не найден.", file=sys.stderr)
        sys.exit(1)

    # Читаем и парсим sys-prod.txt
    with open(prod_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    industries = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line.startswith('Prod_DoSophSetMax'):
            # Извлекаем комментарий (название индустрии)
            comment = ''
            if '#' in line:
                comment = line.split('#', 1)[1].strip()
            data = parse_prod_line(line)
            if data:
                data['name'] = comment if comment else f"id_{data['id']}"
                industries.append(data)

    # Сортируем по id (числовому)
    industries.sort(key=lambda x: int(x['id']))

    # Разделяем Rural / Urban
    rural = [ind for ind in industries if ind['type1'] == 'Rural']
    urban = [ind for ind in industries if ind['type1'] == 'Urban']

    # Генерируем новую строку для qol.1.d
    new_qol1d = build_qol1d_string(rural, urban)

    # Обновляем файл локализации
    update_localisation_file(loc_path, new_qol1d)

if __name__ == "__main__":
    main()