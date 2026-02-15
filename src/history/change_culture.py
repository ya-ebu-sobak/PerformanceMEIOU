import os
import re
import sys
from pathlib import Path

# ----- Настройка кодировок -----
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
    # Сначала проверяем наличие BOM
    with open(file_path, 'rb') as f:
        raw = f.read(4)
    # UTF-8 BOM
    if raw.startswith(b'\xef\xbb\xbf'):
        return 'utf-8-sig'
    # UTF-16 LE BOM
    if raw.startswith(b'\xff\xfe'):
        return 'utf-16-le'
    # UTF-16 BE BOM
    if raw.startswith(b'\xfe\xff'):
        return 'utf-16-be'
    # UTF-32 (редко) – можно добавить при необходимости

    if HAS_CHARDET:
        with open(file_path, 'rb') as f:
            raw_data = f.read(10000)
        result = chardet.detect(raw_data)
        if result['confidence'] > 0.7:
            return result['encoding']
    # Перебор популярных кодировок
    for enc in COMMON_ENCODINGS:
        try:
            with open(file_path, 'r', encoding=enc) as f:
                f.read()
            return enc
        except UnicodeDecodeError:
            continue
    return None

def read_file_safe(file_path):
    """Читает файл, автоматически определяя кодировку."""
    enc = detect_encoding(file_path)
    if enc is None:
        raise UnicodeDecodeError(f"Не удалось определить кодировку {file_path}")
    with open(file_path, 'r', encoding=enc) as f:
        return f.read(), enc

# ----- Основная логика -----
def update_culture_files(tag, new_culture, root_dir='.'):
    """
    Находит файл страны <tag> - ... и обновляет в нём primary_culture.
    Затем ищет все .txt файлы с owner = <tag> и меняет в них culture.
    """
    root = Path(root_dir).resolve()
    print(f"Поиск в: {root}")
    txt_files = list(root.rglob('*.txt'))
    print(f"Найдено .txt файлов: {len(txt_files)}")

    # 1. Файл страны (начинается с тега, не обязательно через дефис)
    country_file = None
    # Паттерн: имя начинается с тега, после него возможны любые символы, заканчивается .txt
    tag_pattern = re.compile(rf'^{re.escape(tag)}.*\.txt$', re.IGNORECASE)
    for fp in txt_files:
        if tag_pattern.match(fp.name):
            country_file = fp
            print(f"✅ Файл страны: {fp}")
            break

    if not country_file:
        print(f"❌ Файл страны с тегом '{tag}' не найден!")
        return False

    # Обновляем primary_culture в файле страны
    update_field_in_file(country_file, 'primary_culture', new_culture)

    # 2. Ищем все файлы, где owner = tag (с возможным комментарием)
    # Паттерн допускает: owner = "LEO" # комментарий
    #                owner=LEO
    #                owner = 'LEO'
    owner_pattern = re.compile(
        rf'^\s*owner\s*=\s*["\']?{re.escape(tag)}["\']?(?:\s*#.*)?$',
        re.IGNORECASE | re.MULTILINE
    )

    for fp in txt_files:
        if fp == country_file:
            continue
        try:
            content, enc = read_file_safe(fp)
            # Ищем все строки с owner = tag (чтобы видеть, что нашли)
            matches = owner_pattern.findall(content)
            if matches:
                print(f"🔍 Найден owner в: {fp}")
                # Для отладки покажем первую строку, где найден owner
                for line in content.splitlines():
                    if owner_pattern.match(line):
                        print(f"   Строка: {line.strip()}")
                        break
                update_field_in_file(fp, 'culture', new_culture)
        except Exception as e:
            print(f"⚠️ Пропущен {fp}: {e}")

    return True

def update_field_in_file(file_path, field_name, new_value, replace_all=False):
    """
    Обновляет поле field_name в файле.
    replace_all = True – заменяет все вхождения, иначе только первое.
    """
    try:
        content, encoding = read_file_safe(file_path)
        lines = content.splitlines(keepends=True)

        # Паттерн для поиска строки вида: field = значение # комментарий
        # Группы: 1 – всё до значения (отступ, field, =, пробелы)
        #         2 – значение (включая кавычки, если есть)
        #         3 – пробелы после значения
        pattern = re.compile(
            rf'^(\s*{re.escape(field_name)}\s*=\s*)(.*?)(\s*)(?:#.*)?$',
            re.IGNORECASE
        )

        updated = False
        new_lines = []
        for line in lines:
            match = pattern.match(line)
            if match and (not updated or replace_all):
                prefix = match.group(1)   # часть до значения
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

        # Запись обратно в той же кодировке
        with open(file_path, 'w', encoding=encoding) as f:
            f.writelines(new_lines)

    except Exception as e:
        print(f"❌ Ошибка при обновлении {file_path}: {e}")

# ----- Интерфейс -----
def main():
    print("=== Улучшенный скрипт изменения culture ===")
    print("Формат: <тег> <новая_culture> [корневая_папка]")
    print("Пример: SDB persian")
    print("        SDB persian D:/Games/Europa Universalis IV/history")
    print("Для выхода введите 'exit'\n")

    if len(sys.argv) >= 3:
        tag = sys.argv[1]
        new_culture = sys.argv[2]
        root = sys.argv[3] if len(sys.argv) > 3 else '.'
        update_culture_files(tag, new_culture, root)
    else:
        while True:
            try:
                inp = input("Ввод: ").strip()
                if inp.lower() in ('exit', 'quit'):
                    break
                if not inp:
                    continue
                parts = inp.split()
                if len(parts) < 2:
                    print("Ошибка: нужно минимум тег и новая культура")
                    continue
                tag = parts[0]
                new_culture = parts[1]
                root = parts[2] if len(parts) > 2 else '.'
                update_culture_files(tag, new_culture, root)
                print("---")
            except KeyboardInterrupt:
                print("\nВыход")
                break

if __name__ == "__main__":
    main()