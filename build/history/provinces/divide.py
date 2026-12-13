import os
import re

def split_value(match):
    val = float(match.group(1))
    return f"value = {val / 2:.3f}"

def process_cloning(all_input, current_dir):
    parts = all_input.split()
    if len(parts) < 2:
        print("❌ Ошибка: Вы должны ввести как минимум два ID (источник и цель).")
        return

    # Первое число — источник, остальные — цели
    source_input = parts[0]
    target_ids = parts[1:]

    # Обновляем список файлов в папке на случай, если они изменились
    all_files = os.listdir(current_dir)
    
    # Ищем исходный файл
    source_pattern = re.compile(rf"^{source_input}(\s*-|\.txt$)")
    source_file = None
    for file in all_files:
        if file.endswith('.txt') and source_pattern.match(file):
            source_file = file
            break
            
    if not source_file:
        print(f"❌ Ошибка: Исходный файл с номером '{source_input}' НЕ НАЙДЕН!")
        return

    source_path = os.path.join(current_dir, source_file)

    try:
        with open(source_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
    except Exception as e:
        print(f"❌ Не удалось прочитать файл {source_file}: {e}")
        return

    # Поиск блоков дат с начала строки
    date_block_start_pattern = re.compile(r"^\s*(\d+(?:\.\d+)*\s*=\s*\{)", re.M)
    match = date_block_start_pattern.search(content)
    
    if not match:
        print("⚠ Внимание: Блоки дат не найдены. Файлы будут скопированы без изменений.")
        modified_content = content
    else:
        split_index = match.start()
        header_content = content[:split_index]
        dynamic_content = content[split_index:]
        modified_dynamic = re.sub(r"value\s*=\s*([\d.]+)", split_value, dynamic_content)
        modified_content = header_content + modified_dynamic

    # 1. Обновляем исходный файл
    try:
        with open(source_path, 'w', encoding='utf-8') as f:
            f.write(modified_content)
        print(f"🔄 Файл-источник '{source_file}' успешно обновлен (поделен пополам).")
    except Exception as e:
        print(f"❌ Ошибка при обновлении исходного файла {source_file}: {e}")
        return

    # 2. Записываем в целевые файлы
    for target_id in target_ids:
        target_pattern = re.compile(rf"^{target_id}(\s*-|\.txt$)")
        target_file = None
        
        for file in all_files:
            if file.endswith('.txt') and target_pattern.match(file):
                target_file = file
                break
        
        if not target_file:
            target_file = f"{target_id}.txt"
            print(f"ℹ️ Создаю новый файл: {target_file}")
        else:
            print(f"ℹ️ Перезаписываю существующий: {target_file}")

        target_path = os.path.join(current_dir, target_file)

        try:
            with open(target_path, 'w', encoding='utf-8') as f:
                f.write(modified_content)
            print(f"  --> Успешно записано в {target_file}!")
        except Exception as e:
            print(f"❌ Ошибка при записи в файл {target_file}: {e}")

def main():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"Работаем в папке: {current_dir}")
    print("Для выхода из программы введите слово: выход\n")

    # Бесконечный цикл, чтобы скрипт не закрывался
    while True:
        print("-" * 50)
        user_input = input("Введите ID источника и цели через пробел (например, 747 3696): ").strip()
        
        if user_input.lower() == 'выход':
            print("Программа завершена.")
            break
            
        if not user_input:
            continue
            
        process_cloning(user_input, current_dir)
        print() # Пустая строка для читаемости перед следующим вводом

if __name__ == "__main__":
    main()
