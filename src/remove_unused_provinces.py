import re
import os
import shutil

# ====== НАСТРОЙКИ ======
ERROR_LOG = "error.log"          # путь к error.log (относительно текущей папки)
# Список имён файлов, которые будем обрабатывать (рекурсивно)
TARGET_FILES = ["area.txt", "tradenodes.txt"]
# Для area.txt будем комментировать пустые блоки, для остальных – только удалять числа
COMMENT_EMPTY_BLOCKS_FOR = ["area.txt"]

# ====== 1. Читаем error.log (автоподбор кодировки) ======
print("Текущая папка:", os.getcwd())
encodings = ['utf-8', 'cp1251', 'cp1252', 'latin-1']

content_err = None
for enc in encodings:
    try:
        with open(ERROR_LOG, 'r', encoding=enc) as f:
            content_err = f.read()
        print(f"error.log прочитан в кодировке {enc}")
        break
    except UnicodeDecodeError:
        continue
    except Exception as e:
        print(f"Ошибка с кодировкой {enc}: {e}")

if content_err is None:
    input(f"Не удалось прочитать {ERROR_LOG}. Нажмите Enter...")
    exit(1)

bad_provinces = set()
for line in content_err.splitlines():
    m = re.search(r"Province\s+(\d+)\s+has no pixels", line)
    if m:
        bad_provinces.add(int(m.group(1)))

print(f"Найдено провинций для удаления: {len(bad_provinces)}")
if bad_provinces:
    print("Первые 10:", sorted(bad_provinces)[:10])
else:
    print("В error.log не найдено подходящих строк. Завершаем.")
    input("Нажмите Enter...")
    exit(0)

# ====== 2. Функция обработки одного файла ======
def process_file(filepath, bad_set, comment_empty):
    """Обрабатывает файл: удаляет номера из bad_set, при необходимости комментирует пустые блоки."""
    # Читаем файл с автоподбором кодировки
    lines = None
    for enc in encodings:
        try:
            with open(filepath, 'r', encoding=enc) as f:
                lines = f.readlines()
            print(f"  Файл {filepath} прочитан в кодировке {enc}")
            break
        except UnicodeDecodeError:
            continue
        except Exception as e:
            print(f"  Ошибка с кодировкой {enc}: {e}")

    if lines is None:
        print(f"  Не удалось прочитать {filepath}, пропускаем.")
        return

    # Разбиваем на блоки по фигурным скобкам (с учётом вложенности)
    blocks = []
    current_block = None
    brace_count = 0
    block_lines = []
    block_name = None
    block_start = 0

    for idx, line in enumerate(lines):
        stripped = line.strip()
        if brace_count == 0:
            if '=' in line and '{' in line:
                block_name = line.split('=')[0].strip()
                brace_count = line.count('{') - line.count('}')
                block_lines = [line]
                block_start = idx
                if brace_count == 0:  # однострочный блок
                    blocks.append({'name': block_name, 'lines': block_lines, 'start': block_start, 'end': idx})
                    block_name = None
                    block_lines = []
            else:
                blocks.append({'name': None, 'lines': [line], 'start': idx, 'end': idx})
        else:
            block_lines.append(line)
            brace_count += line.count('{') - line.count('}')
            if brace_count == 0:
                blocks.append({'name': block_name, 'lines': block_lines, 'start': block_start, 'end': idx})
                block_name = None
                block_lines = []

    if block_lines:
        blocks.append({'name': block_name, 'lines': block_lines, 'start': block_start, 'end': len(lines)-1})

    # Обрабатываем блоки
    output_lines = []
    total_removed = 0
    total_commented = 0

    for block in blocks:
        if block['name'] is None:
            output_lines.extend(block['lines'])
            continue

        # Собираем все числа в блоке
        nums_in_block = set()
        for line in block['lines']:
            for num_str in re.findall(r'\b\d+\b', line):
                nums_in_block.add(int(num_str))

        # Удаляем плохие номера
        remaining_nums = nums_in_block - bad_set
        removed_in_block = nums_in_block - remaining_nums
        total_removed += len(removed_in_block)

        if comment_empty and len(remaining_nums) == 0:
            # Блок пуст – комментируем все строки
            for line in block['lines']:
                if not line.lstrip().startswith('#'):
                    output_lines.append('#' + line)
                else:
                    output_lines.append(line)
            total_commented += 1
        else:
            # Удаляем плохие числа из строк
            for line in block['lines']:
                def repl(m):
                    num = int(m.group(0))
                    return '' if num in bad_set else m.group(0)
                new_line = re.sub(r'\b\d+\b', repl, line)
                output_lines.append(new_line)

    print(f"  Удалено чисел: {total_removed}, закомментировано блоков: {total_commented}")

    # Создаём резервную копию
    backup = filepath + ".bak"
    shutil.copy2(filepath, backup)

    # Записываем изменения
    with open(filepath, 'w', encoding='utf-8') as f:
        f.writelines(output_lines)
    print(f"  Файл {filepath} обновлён (бэкап: {backup})")

# ====== 3. Рекурсивный обход подпапок ======
print("\nПоиск целевых файлов...")
found_files = []
for root, dirs, files in os.walk("."):
    for fname in files:
        if fname.lower() in [name.lower() for name in TARGET_FILES]:
            full_path = os.path.join(root, fname)
            found_files.append(full_path)

if not found_files:
    print("Не найдено ни одного файла area.txt или tradenodes.txt.")
else:
    print(f"Найдено файлов: {len(found_files)}")
    for fpath in found_files:
        fname = os.path.basename(fpath)
        comment_empty = fname.lower() in [name.lower() for name in COMMENT_EMPTY_BLOCKS_FOR]
        print(f"\nОбработка: {fpath} (комментировать пустые блоки: {comment_empty})")
        process_file(fpath, bad_provinces, comment_empty)

print("\nГотово!")
input("Нажмите Enter для выхода...")