import os
import re
from typing import List, Tuple, Optional

def find_matching_brace(lines: List[str], start_line: int, start_char: int) -> Optional[Tuple[int, int]]:
    """Находит позицию закрывающей скобки для открывающей в (start_line, start_char)."""
    stack = 0
    line_idx = start_line
    char_idx = start_char
    while line_idx < len(lines):
        line = lines[line_idx]
        start = char_idx if line_idx == start_line else 0
        for j in range(start, len(line)):
            ch = line[j]
            if ch == '{':
                stack += 1
            elif ch == '}':
                stack -= 1
                if stack == 0:
                    return (line_idx, j)
        line_idx += 1
        char_idx = 0
    return None

def get_indent_of_line(line: str) -> str:
    """Возвращает пробелы/табуляции в начале строки."""
    return line[:len(line) - len(line.lstrip())]

def has_nm_ratio_in_block(lines: List[str], open_line: int, open_char: int, close_line: int, close_char: int) -> bool:
    """Проверяет, есть ли 'lhs = NM_Ratio' внутри блока."""
    for i in range(open_line, close_line + 1):
        line = lines[i]
        if i == close_line:
            part = line[:close_char]
        elif i == open_line:
            part = line[open_char + 1:]
        else:
            part = line
        if 'lhs = NM_Ratio' in part:
            return True
    return False

def process_file(file_path: str, culture: str) -> Tuple[bool, List[str]]:
    """Возвращает (изменён_ли_файл, список_сообщений)."""
    messages = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except (UnicodeDecodeError, IOError) as e:
        messages.append(f"  ⚠️ Пропущен (не текст): {e}")
        return False, messages

    # Проверяем наличие строки culture = ...
    culture_pattern = re.compile(rf'culture\s*=\s*"?{re.escape(culture)}"?', re.IGNORECASE)
    has_culture = any(culture_pattern.search(line) for line in lines)
    if not has_culture:
        messages.append(f"  ❌ Культура '{culture}' не найдена")
        return False, messages
    messages.append(f"  ✅ Культура '{culture}' присутствует")

    # Ищем все вхождения 200.1.1 = { и 450.1.1 = { (гибко)
    target_patterns = [
        re.compile(r'200\.1\.1\s*=\s*\{'),
        re.compile(r'450\.1\.1\s*=\s*\{')
    ]

    blocks = []  # (строка_открытия, позиция_скобки)
    for i, line in enumerate(lines):
        for pat in target_patterns:
            match = pat.search(line)
            if match:
                brace_pos = line.find('{', match.start())
                if brace_pos != -1:
                    blocks.append((i, brace_pos))
                    break

    if not blocks:
        messages.append(f"  ⚠️ Нет блоков 200.1.1 или 450.1.1")
        return False, messages
    messages.append(f"  🔍 Найдено блоков: {len(blocks)}")

    # Обрабатываем блоки с конца, чтобы не сбить индексы
    modified = False
    insertions = []  # (строка_вставки, текст_строки)
    for open_line, open_char in reversed(blocks):
        closing = find_matching_brace(lines, open_line, open_char)
        if not closing:
            messages.append(f"  ⚠️ Не найдена закрывающая скобка для блока на строке {open_line+1}")
            continue
        close_line, close_char = closing

        if has_nm_ratio_in_block(lines, open_line, open_char, close_line, close_char):
            messages.append(f"  ℹ️ Блок на строке {open_line+1} уже содержит NM_Ratio")
            continue

        # Определяем отступ для новой строки
        indent = None
        # Ищем первую непустую строку после открывающей скобки
        for j in range(open_line + 1, close_line + 1):
            test_line = lines[j].rstrip('\n')
            if test_line.strip():
                indent = get_indent_of_line(test_line)
                break
        if indent is None:
            base_indent = get_indent_of_line(lines[open_line])
            indent = base_indent + '    '

        new_line = indent + 'set_key = { lhs = NM_Ratio value = 12.000 }\n'
        # Запоминаем вставку перед закрывающей скобкой
        insertions.append((close_line, new_line))
        modified = True
        messages.append(f"  ✅ Блок на строке {open_line+1} будет дополнен")

    # Вставляем строки (уже в обратном порядке, потому что reversed)
    for line_idx, new_line in insertions:
        lines.insert(line_idx, new_line)

    if modified:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        messages.append(f"  💾 Файл сохранён")
    else:
        messages.append(f"  ⏭️ Нет изменений")

    return modified, messages

def main():
    print("=" * 70)
    print("Скрипт добавления set_key = { lhs = NM_Ratio value = 40.000 }")
    print("в блоки 200.1.1 = { ... } и 450.1.1 = { ... }")
    print("для всех файлов, содержащих culture = <ваша_культура>")
    print("=" * 70)

    culture = input("\nВведите культуру (например, hebrew, iapyges): ").strip()
    if not culture:
        print("❌ Культура не введена.")
        input("\nНажмите Enter для выхода...")
        return

    root_dir = input("Введите путь к папке (Enter для текущей): ").strip()
    if not root_dir:
        root_dir = '.'

    if not os.path.isdir(root_dir):
        print(f"❌ '{root_dir}' не является папкой.")
        input("\nНажмите Enter для выхода...")
        return

    print(f"\nПоиск в '{root_dir}'...\n")

    modified_files = []
    total_checked = 0

    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            full_path = os.path.join(dirpath, filename)
            total_checked += 1
            print(f"\n📄 {full_path}")
            changed, msgs = process_file(full_path, culture)
            for msg in msgs:
                print(msg)
            if changed:
                modified_files.append(full_path)

    print("\n" + "=" * 70)
    print(f"Обработано файлов: {total_checked}")
    if modified_files:
        print(f"✅ Изменённые файлы ({len(modified_files)}):")
        for f in modified_files:
            print(f"  • {f}")
    else:
        print("❌ Нет изменённых файлов.")
    print("=" * 70)
    input("\nНажмите Enter для выхода...")

if __name__ == "__main__":
    main()