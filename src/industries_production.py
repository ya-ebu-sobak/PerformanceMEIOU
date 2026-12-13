#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import sys
from pathlib import Path

PRODUCT_MAP = {
    1: "Food", 2: "Salt", 4: "Fiber", 5: "Fuel", 6: "Raw",
    9: "Exotics", 10: "Timber", 21: "Consumer", 22: "Military",
    23: "Naval", 24: "Industrial", 25: "Luxury", 41: "Knowledge",
    51: "Commerce",
}

NAME_OVERRIDES = {
    'New Luxury Cloth': 'luxury_cloth',
    'Religious Knowledge': 'reli_learning',
    'Urban Commerce': 'urban_commerce',
    'Rural Commerce': 'rural_commerce',
    'Higher Learning': 'higher_learning',
    'Cottage Industry': 'cottage',
}

def parse_set_key(line):
    pattern = re.compile(
        r'set_key\s*=\s*\{\s*lhs\s*=\s*Prod_S\$slot\$(Sply|Dmnd)B(\d+)\s*value\s*=\s*([\d.]+)\s*\}'
    )
    m = pattern.search(line)
    if not m:
        return None
    return m.group(1), int(m.group(2)), float(m.group(3))

def parse_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    industries = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].strip()
        m = re.match(r'Prod_AddProduceHelper(\d+)\s*=\s*\{\s*#\s*(.*)', line)
        if m:
            ind_id = int(m.group(1))
            ind_name = m.group(2).strip()
            brace_depth = 1
            block_lines = []
            i += 1
            while i < n and brace_depth > 0:
                current_line = lines[i]
                brace_depth += current_line.count('{') - current_line.count('}')
                block_lines.append(current_line)
                i += 1

            outputs, inputs = [], []
            for bline in block_lines:
                parsed = parse_set_key(bline)
                if parsed:
                    typ, num, val = parsed
                    prod_name = PRODUCT_MAP.get(num, f"Unknown({num})")
                    if typ == 'Sply':
                        outputs.append((prod_name, val))
                    else:
                        inputs.append((prod_name, val))

            industries.append({
                'id': ind_id,
                'name': ind_name,
                'outputs': outputs,
                'inputs': inputs,
            })
        else:
            i += 1

    return industries

def slugify(name):
    if name in NAME_OVERRIDES:
        return NAME_OVERRIDES[name]
    s = name.lower()
    s = re.sub(r'[^a-z0-9]+', '_', s)
    return s.strip('_')

def fmt_val(v):
    if v == int(v):
        return str(int(v))
    return f"{v:g}"

def build_tooltip(ind):
    out_parts = [f"{n} {fmt_val(v)}" for n, v in ind['outputs'] if v != 0]
    in_parts  = [f"{n} {fmt_val(v)}" for n, v in ind['inputs']  if v != 0]
    out_str = ", ".join(out_parts) if out_parts else "none"
    in_str  = ", ".join(in_parts)  if in_parts  else "none"
    return f"§GOutput:§! {out_str}\\n§RInput:§! {in_str}"

def update_yml(yml_path, tooltips):
    if yml_path.exists():
        with open(yml_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    else:
        lines = ["l_english:\n"]

    replaced, added = [], []
    for tt_name, tt_val in tooltips.items():
        pattern = re.compile(r'^(\s*)' + re.escape(tt_name) + r'\s*:.*$')
        found = False
        for idx, line in enumerate(lines):
            m = pattern.match(line)
            if m:
                indent = m.group(1)
                lines[idx] = f'{indent}{tt_name}: "{tt_val}"\n'
                found = True
                replaced.append(tt_name)
                break
        if not found:
            lines.append(f' {tt_name}: "{tt_val}"\n')
            added.append(tt_name)

    yml_path.parent.mkdir(parents=True, exist_ok=True)
    with open(yml_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)

    return replaced, added

def find_input_file():
    candidates = [
        Path("Sys-prod_misc.txt"),
        Path("sys-prod_misc.txt"),
        Path("common") / "scripted_effects" / "Sys-prod_misc.txt",
        Path("scripted_effects") / "Sys-prod_misc.txt",
    ]
    for c in candidates:
        if c.exists():
            return c
    return None

def main():
    try:
        if len(sys.argv) > 1:
            input_path = Path(sys.argv[1])
        else:
            input_path = find_input_file()
            if input_path is None:
                print("Не удалось найти Sys-prod_misc.txt.")
                print("Использование: python parse_prod_misc.py [путь_к_файлу] [путь_к_yml]")
                return

        if not input_path.exists():
            print(f"Файл {input_path} не найден.")
            return

        print(f"Читаю: {input_path.resolve()}\n")
        industries = parse_file(input_path)
        if not industries:
            print("Ничего не найдено. Проверьте блоки Prod_AddProduceHelperXX.")
            return

        tooltips = {}
        for ind in industries:
            tt_name = slugify(ind['name']) + "_qol_tt"
            tooltips[tt_name] = build_tooltip(ind)

        print(f"Найдено производств: {len(industries)}")
        print("Тултипы, которые будут записаны:\n")
        for name, val in tooltips.items():
            print(f' {name}: "{val}"')
            print()

        if len(sys.argv) > 2:
            yml_path = Path(sys.argv[2])
        else:
            yml_path = Path("localisation") / "qol_l_english.yml"

        replaced, added = update_yml(yml_path, tooltips)

        print(f"Файл обновлён: {yml_path.resolve()}")
        print(f"  Заменено:  {len(replaced)}")
        for r in replaced:
            print(f"    {r}")
        print(f"  Добавлено: {len(added)}")
        for a in added:
            print(f"    {a}")

    except Exception as e:
        print(f"Ошибка: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
    input("\nНажмите Enter для выхода...")