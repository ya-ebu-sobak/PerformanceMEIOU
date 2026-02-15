"""
Скрипт для изменения культуры в файлах провинций.
Использование:
    python province_culture.py <новая_культура> <номер1> [номер2 ...] [--root ПАПКА]
Пример:
    python province_culture.py roman 227 1365
    python province_culture.py roman 227 1365 --root "D:/EU4/history/provinces"
Интерактивный режим:
    python province_culture.py
    Ввод: roman 227 1365
"""

import os
import re
import sys
from pathlib import Path

# ---------- Кодировки ----------
try:
    import chardet
    HAS_CHARDET = True
except ImportError:
    HAS_CHARDET = False
    print("Внимание: модуль 'chardet' не установлен. Будет перебор кодировок.")
    print("Установите: pip install chardet\n")

COMMON_ENCODINGS = [
    'utf-8-sig', 'utf-8', 'utf-16', 'utf-16le', 'utf-16be',
    'cp1251', 'cp1252', 'latin-1', 'iso-8859-1', 'koi8-r'
]

def detect_encoding(file_path):
    """Определяет кодировку файла (с поддержкой BOM)."""
    with open(file_path, 'rb') as f:
        raw = f.read(4)
    if raw.startswith(b'\xef\xbb\xbf'):
        return 'utf-8-sig'
    if raw.startswith(b'\xff\xfe'):
        return 'utf-16-le'
    if raw.startswith(b'\xfe\xff'):
        return 'utf-16-be'

    if HAS_CHARDET:
        with open(file_path, 'rb') as f:
            raw_data = f.read(10000)
        result = chardet.detect(raw_data)
        if result['confidence'] > 0.7:
            return result['encoding']
    for enc in COMMON_ENCODINGS:
        try:
            with open(file_path, 'r', encoding=enc) as f:
                f.read()
            return enc
        except UnicodeDecodeError:
            continue
    return None

def read_file_safe(file_path):
    """Читает файл с автоопределением кодировки."""
    enc = detect_encoding(file_path)
    if enc is None:
        raise UnicodeDecodeError(f"Не удалось определить кодировку {file_path}")
    with open(file_path, 'r', encoding=enc) as f:
        return f.read(), enc

# ---------- Обновление поля в файле ----------
def update_field_in_file(file_path, field_name, new_value, replace_all=False):
    """
    Обновляет значение поля field_name в файле.
    replace_all = True — заменяет все вхождения, иначе только первое.
    """
    try:
        content, encoding = read_file_safe(file_path)
        lines = content.splitlines(keepends=True)

        # Шаблон: field = значение (с возможными кавычками и комментарием)
        pattern = re.compile(
            rf'^(\s*{re.escape(field_name)}\s*=\s*)(.*?)(\s*)(?:#.*)?$',
            re.IGNORECASE
        )

        updated = False
        new_lines = []
        for line in lines:
            match = pattern.match(line)
            if match and (not updated or replace_all):
                prefix = match.group(1)   # всё до значения
                old_val = match.group(2).strip()
                suffix = match.group(3)   # пробелы после значения

                # Сохраняем кавычки, если они были
                if old_val.startswith('"') and old_val.endswith('"'):
                    new_val = f'"{new_value}"'
                elif old_val.startswith("'") and old_val.endswith("'"):
                    new_val = f"'{new_value}'"
                else:
                    new_val = new_value

                new_line = f"{prefix}{new_val}{suffix}\n"
                new_lines.append(new_line)
                updated = True
                print(f"   ✏️ {file_path.name}: {field_name} = {new_val}")
            else:
                new_lines.append(line)

        if not updated:
            print(f"   ⚠️ {file_path.name}: поле '{field_name}' не найдено")
            return

        with open(file_path, 'w', encoding=encoding) as f:
            f.writelines(new_lines)

    except Exception as e:
        print(f"❌ Ошибка при обновлении {file_path}: {e}")

# ---------- Поиск файла провинции по точному номеру ----------
def find_province_file(province_id, root_dir='.'):
    """
    Ищет файл с именем вида <province_id> - *.txt
    Возвращает Path или None, если файл не найден.
    """
    root = Path(root_dir).resolve()
    # Паттерн: имя начинается с номера, затем пробел/дефис/любой разделитель,
    # затем любое содержание, заканчивается .txt.
    # Важно: номер должен быть точно в начале, не часть большего числа.
    pattern = re.compile(rf'^{re.escape(str(province_id))}\s*[-–—]?\s*.+\.txt$', re.IGNORECASE)

    for fp in root.rglob('*.txt'):
        if pattern.match(fp.name):
            return fp
    return None

# ---------- Основная функция ----------
def update_provinces_culture(new_culture, province_ids, root_dir='.'):
    """
    Для каждого номера провинции ищет соответствующий файл и меняет в нём culture.
    """
    if not province_ids:
        print("❌ Не указаны номера провинций.")
        return False

    success = True
    for pid in province_ids:
        print(f"\n🔍 Поиск провинции {pid}...")
        province_file = find_province_file(pid, root_dir)
        if province_file is None:
            print(f"❌ Файл для провинции {pid} не найден!")
            success = False
            continue

        print(f"✅ Найден файл: {province_file}")
        update_field_in_file(province_file, 'culture', new_culture)

    return success

# ---------- Интерфейс ----------
def print_help():
    print("""
Использование:
  1. Командная строка:
       python province_culture.py <культура> <номер1> [номер2 ...] [--root ПАПКА]
     Пример:
       python province_culture.py roman 227 1365
       python province_culture.py roman 227 1365 --root "D:/EU4/history/provinces"

  2. Интерактивный режим:
       python province_culture.py
     затем вводите: культура номер1 номер2 ...
     Для выхода: exit
""")

def main():
    # Если нет аргументов — интерактивный режим
    if len(sys.argv) == 1:
        print_help()
        print("\n=== Интерактивный режим ===")
        while True:
            try:
                inp = input("\nВвод: ").strip()
                if inp.lower() in ('exit', 'quit'):
                    break
                if not inp:
                    continue
                parts = inp.split()
                if len(parts) < 2:
                    print("Ошибка: нужно указать культуру и хотя бы один номер провинции")
                    continue
                new_culture = parts[0]
                province_ids = parts[1:]
                root = '.'
                # Проверяем, не указана ли папка через --root
                if '--root' in province_ids:
                    idx = province_ids.index('--root')
                    if idx + 1 < len(province_ids):
                        root = province_ids[idx + 1]
                        province_ids = province_ids[:idx]
                    else:
                        print("Ошибка: после --root нужно указать путь")
                        continue
                update_provinces_culture(new_culture, province_ids, root)
            except KeyboardInterrupt:
                print("\nВыход")
                break
        return

    # Режим командной строки
    # Минимально: 2 аргумента: культура и хотя бы один номер
    if len(sys.argv) < 3:
        print_help()
        sys.exit(1)

    new_culture = sys.argv[1]
    province_ids = []
    root = '.'

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--root':
            if i + 1 < len(sys.argv):
                root = sys.argv[i + 1]
                i += 2
            else:
                print("Ошибка: после --root нужно указать путь")
                sys.exit(1)
        else:
            province_ids.append(sys.argv[i])
            i += 1

    update_provinces_culture(new_culture, province_ids, root)

if __name__ == "__main__":
    main()