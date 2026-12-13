#!/usr/bin/env python3
import os
import re
import sys
import shutil
from collections import OrderedDict

FILENAME = 'sys-rightsinit.txt'

LINE_RE = re.compile(
    r'^(\s*)(Rights|Privilege)_(BU|NO|BG|CL)'
    r'([A-Za-z]+)(\d+(?:\.\d+)?)\s*Apply\s*=\s*yes\s*$'
)

CANON = [
    ('Rights',    'BU'), ('Rights',    'NO'), ('Rights',    'BG'), ('Rights',    'CL'),
    ('Privilege', 'BU'), ('Privilege', 'NO'), ('Privilege', 'BG'), ('Privilege', 'CL'),
]


def find_file():
    here = os.path.dirname(os.path.abspath(__file__))
    for base in (os.getcwd(), here):
        p = os.path.join(base, FILENAME)
        if os.path.isfile(p):
            return p
    for base in (os.getcwd(), here):
        for root, _, files in os.walk(base):
            if FILENAME in files:
                return os.path.join(root, FILENAME)
    return None


def is_blank(s):
    return s.strip() == ''


def find_suspicious(lines):
    """Строки, похожие на <Kind>_<...>Apply = yes, но не подходящие под LINE_RE."""
    bad = []
    for i, line in enumerate(lines, 1):
        if not line.strip():
            continue
        if LINE_RE.match(line):
            continue
        low = line.lower()
        if ('rights_' in low or 'privilege_' in low) and 'yes' in low and '=' in line:
            bad.append((i, line))
    return bad


def convert(text):
    lines = text.split('\n')
    result = []
    i = 0
    count = 0
    while i < len(lines):
        m = LINE_RE.match(lines[i])
        if not m:
            result.append(lines[i])
            i += 1
            continue

        indent = m.group(1)
        run = []
        while i < len(lines):
            cur = lines[i]
            mc = LINE_RE.match(cur)
            if mc and mc.group(1) == indent:
                run.append(mc)
                i += 1
            elif is_blank(cur):
                j = i + 1
                while j < len(lines) and is_blank(lines[j]):
                    j += 1
                if j < len(lines):
                    mj = LINE_RE.match(lines[j])
                    if mj and mj.group(1) == indent:
                        i = j
                        continue
                break
            else:
                break

        count += len(run)

        groups = OrderedDict()
        for mc in run:
            kind, group, key, val = mc.group(2), mc.group(3), mc.group(4), mc.group(5)
            gk = (kind, group)
            groups.setdefault(gk, [])
            groups[gk] = [(k, v) for (k, v) in groups[gk] if k != key]
            groups[gk].append((key, val))

        keys = [gk for gk in CANON if gk in groups]
        keys += [gk for gk in groups if gk not in keys]

        for kind, group in keys:
            body = ' '.join(f'{k}={v}' for k, v in groups[(kind, group)])
            result.append(f'{indent}{kind}_Apply{group} = {{ {body} }}')

    return '\n'.join(result), count


def main():
    path = find_file()
    if not path:
        print(f'Не найден {FILENAME}.')
        print('Положи скрипт в ту же папку, что и файл, или запусти из этой папки.')
        sys.exit(1)

    print(f'Файл: {path}')

    with open(path, encoding='utf-8') as f:
        text = f.read()

    suspicious = find_suspicious(text.split('\n'))
    new_text, count = convert(text)

    if count == 0:
        print('Строк вида Rights_XXXApply = yes не найдено — файл не тронут.')
        if suspicious:
            print('\nНО найдены подозрительные строки (не распознаны):')
            for n, l in suspicious:
                print(f'  строка {n}: {l.rstrip()}')
        return

    backup = path + '.bak'
    if not os.path.exists(backup):
        shutil.copy2(path, backup)
        print(f'Бэкап: {backup}')

    if new_text != text:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_text)
        print(f'Записано. Сконвертировано строк Apply=yes: {count}')
    else:
        print('Файл уже в нужном формате — изменений нет.')

    if suspicious:
        print(f'\n⚠ Найдены подозрительные строки, НЕ сконвертированы ({len(suspicious)} шт.):')
        for n, l in suspicious:
            print(f'  строка {n}: {l.rstrip()}')
        print('Проверь их вручную — вероятно опечатка в имени ключа.')
    else:
        print('\nВсё ок — все Apply=yes строки распознаны корректно.')


if __name__ == '__main__':
    main()