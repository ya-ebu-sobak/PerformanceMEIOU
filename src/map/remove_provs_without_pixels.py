import re
import os

# ====== НАСТРОЙКИ ======
ERROR_LOG = "error.log"
AREA_FILE = "area.txt"
OUTPUT_FILE = "area_clean.txt"   # замените на "area.txt" для перезаписи (сделайте бэкап!)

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
    input("Не удалось прочитать error.log. Нажмите Enter...")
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
    print("В error.log не найдено подходящих строк. Проверьте формат.")

# ====== 2. Читаем area.txt построчно (с автоподбором кодировки) ======
lines = None
for enc in encodings:
    try:
        with open(AREA_FILE, 'r', encoding=enc) as f:
            lines = f.readlines()
        print(f"area.txt прочитан в кодировке {enc}")
        break
    except UnicodeDecodeError:
        continue
    except Exception as e:
        print(f"Ошибка с кодировкой {enc}: {e}")

if lines is None:
    input("Не удалось прочитать area.txt. Нажмите Enter...")
    exit(1)

# ====== 3. Разбираем файл на блоки ======
# Блоки определяем по фигурным скобкам, учитывая вложенность (на случай, если она есть)
blocks = []          # список словарей: { 'name': str, 'lines': list, 'start': idx, 'end': idx }
current_block = None
brace_count = 0
block_lines = []
block_name = None
block_start = 0

for idx, line in enumerate(lines):
    stripped = line.strip()
    # Если мы не внутри блока, ищем начало
    if brace_count == 0:
        # Проверяем, есть ли '=' и '{' в строке (признак начала блока)
        if '=' in line and '{' in line:
            # Начинаем новый блок
            block_name = line.split('=')[0].strip()
            brace_count = line.count('{') - line.count('}')
            block_lines = [line]
            block_start = idx
            # Если блок однострочный (закрывающая скобка есть в той же строке)
            if brace_count == 0:
                blocks.append({'name': block_name, 'lines': block_lines, 'start': block_start, 'end': idx})
                block_name = None
                block_lines = []
        else:
            # Это не блок (комментарий, пустая строка, текст вне блока)
            blocks.append({'name': None, 'lines': [line], 'start': idx, 'end': idx})
    else:
        # Мы внутри блока
        block_lines.append(line)
        brace_count += line.count('{') - line.count('}')
        if brace_count == 0:
            # Блок завершён
            blocks.append({'name': block_name, 'lines': block_lines, 'start': block_start, 'end': idx})
            block_name = None
            block_lines = []

# Если остался незакрытый блок (редко), добавим его
if block_lines:
    blocks.append({'name': block_name, 'lines': block_lines, 'start': block_start, 'end': len(lines)-1})

# ====== 4. Обрабатываем каждый блок ======
output_lines = []
total_blocks_commented = 0

for block in blocks:
    if block['name'] is None:
        # Не блок – просто копируем строки как есть
        output_lines.extend(block['lines'])
        continue

    # Собираем все числа в этом блоке (уникальные)
    nums_in_block = set()
    for line in block['lines']:
        for num_str in re.findall(r'\b\d+\b', line):
            nums_in_block.add(int(num_str))

    # Удаляем плохие номера
    remaining_nums = nums_in_block - bad_provinces

    if len(remaining_nums) == 0:
        # Блок стал пустым – комментируем все его строки
        for line in block['lines']:
            if not line.lstrip().startswith('#'):
                output_lines.append('#' + line)
            else:
                output_lines.append(line)  # уже закомментировано
        total_blocks_commented += 1
    else:
        # Блок не пуст – удаляем плохие числа из каждой строки, сохраняя формат
        for line in block['lines']:
            def repl(m):
                num = int(m.group(0))
                return '' if num in bad_provinces else m.group(0)
            new_line = re.sub(r'\b\d+\b', repl, line)
            output_lines.append(new_line)

print(f"Закомментировано блоков (областей) без провинций: {total_blocks_commented}")

# ====== 5. Запись результата ======
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    f.writelines(output_lines)

print(f"Готово! Результат сохранён в '{OUTPUT_FILE}'")
input("Нажмите Enter для выхода...")