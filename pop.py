import re
import os
import sys

def find_and_replace_population(culture, new_value):
    """
    Ищет файлы с указанной культурой и заменяет значения популяции после 100.1.1
    """
    # Регулярные выражения для поиска
    culture_pattern = re.compile(rf'culture\s*=\s*{culture}', re.IGNORECASE)
    date_pattern = re.compile(r'^\s*100\.1\.1')
    
    # Паттерны для замены значений популяции
    rural_pattern = re.compile(
        r'(\s*set_key\s*=\s*{\s*lhs\s*=\s*starting_rural_pop_1350\s*value\s*=\s*)(\d+)',
        re.IGNORECASE
    )
    urban_pattern = re.compile(
        r'(\s*set_key\s*=\s*{\s*lhs\s*=\s*starting_urban_pop_1350\s*value\s*=\s*)(\d+)',
        re.IGNORECASE
    )
    
    # Счётчики
    processed_files = 0
    changed_files = 0
    total_replacements = 0
    
    print(f"Поиск файлов с культурой: {culture}")
    print(f"Новое значение популяции: {new_value}")
    print("-" * 50)
    
    # Рекурсивный обход всех файлов
    for root, dirs, files in os.walk('.'):
        for filename in files:
            # Пропускаем системные файлы и самого себя
            if filename.startswith('.') or filename == os.path.basename(__file__):
                continue
                
            filepath = os.path.join(root, filename)
            
            try:
                # Читаем файл
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                
                # Проверяем, есть ли указанная культура в файле
                has_culture = False
                for line in lines:
                    if culture_pattern.search(line):
                        has_culture = True
                        break
                
                if not has_culture:
                    continue
                
                processed_files += 1
                
                # Ищем блок, начинающийся с 100.1.1
                start_index = None
                end_index = len(lines)
                
                # Находим начало блока 100.1.1
                for i, line in enumerate(lines):
                    if date_pattern.search(line):
                        start_index = i
                        break
                
                # Если блока 100.1.1 нет, пропускаем файл
                if start_index is None:
                    print(f"○ {filename}: культура найдена, но нет блока 100.1.1")
                    continue
                
                # Находим конец блока (следующую дату или закрывающую скобку)
                brace_count = 0
                in_block = False
                
                for i in range(start_index, len(lines)):
                    line = lines[i]
                    
                    # Начинаем подсчёт скобок при вхождении в блок
                    if '{' in line and i == start_index:
                        brace_count += line.count('{')
                        in_block = True
                        continue
                    
                    if in_block:
                        brace_count += line.count('{')
                        brace_count -= line.count('}')
                        
                        # Если все скобки закрыты, это конец блока
                        if brace_count <= 0:
                            end_index = i + 1
                            break
                
                # Заменяем значения популяции в найденном блоке
                file_changed = False
                file_replacements = 0
                
                for i in range(start_index, min(end_index, len(lines))):
                    line = lines[i]
                    
                    # Заменяем rural population
                    if rural_pattern.search(line):
                        new_line = rural_pattern.sub(rf'\g<1>{new_value}', line)
                        if new_line != line:
                            lines[i] = new_line
                            file_changed = True
                            file_replacements += 1
                    
                    # Заменяем urban population
                    if urban_pattern.search(line):
                        new_line = urban_pattern.sub(rf'\g<1>{new_value}', line)
                        if new_line != line:
                            lines[i] = new_line
                            file_changed = True
                            file_replacements += 1
                
                # Если были изменения, сохраняем файл
                if file_changed:
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.writelines(lines)
                    
                    changed_files += 1
                    total_replacements += file_replacements
                    print(f"✓ {filename}: {file_replacements} замен")
                else:
                    print(f"○ {filename}: культура и блок найдены, но замен не требуется")
            
            except Exception as e:
                print(f"✗ {filename}: ошибка - {e}")
    
    return processed_files, changed_files, total_replacements

def main_loop():
    """
    Основной цикл работы скрипта
    """
    print("=" * 60)
    print("=== ЗАМЕНА ПОПУЛЯЦИИ ДЛЯ КУЛЬТУР ===")
    print("=" * 60)
    print()
    print("Этот скрипт ищет файлы с определённой культурой")
    print("и заменяет значения rural/urban популяции после даты 100.1.1")
    print()
    print("ЗАМЕНЯЕМЫЕ СТРОКИ:")
    print("  set_key = { lhs = starting_rural_pop_1350 value = ЧИСЛО }")
    print("  set_key = { lhs = starting_urban_pop_1350 value = ЧИСЛО }")
    print()
    print("УСЛОВИЯ ЗАМЕНЫ:")
    print("  1. Файл должен содержать указанную культуру")
    print("  2. Значения заменяются только в блоке после 100.1.1")
    print("  3. Заменяются оба значения (rural и urban) на одинаковое число")
    print()
    print("ФОРМАТ ВВОДА:")
    print("  [культура] [число]")
    print()
    print("ПРИМЕРЫ:")
    print("  flemish 1000      → найдет culture = flemish, заменит на 1000")
    print("  french 2500       → найдет culture = french, заменит на 2500")
    print("  german 1500       → найдет culture = german, заменит на 1500")
    print()
    print("Для выхода введите: exit, quit или 0")
    print("=" * 60)
    
    while True:
        print()
        print("-" * 40)
        
        # Запрос ввода
        user_input = input("Введите культуру и значение: ").strip()
        
        # Проверка на выход
        if user_input.lower() in ['exit', 'quit', 'выход', '0']:
            print("\nВыход из программы...")
            break
        
        if not user_input:
            print("Ошибка: не введены данные")
            continue
        
        # Разбираем ввод
        parts = user_input.split()
        
        if len(parts) < 2:
            print("Ошибка: нужно указать культуру и число")
            continue
        
        culture = parts[0]
        value_str = parts[1]
        
        # Проверяем, что значение - число
        if not value_str.isdigit():
            print(f"Ошибка: '{value_str}' не является числом")
            continue
        
        new_value = int(value_str)
        
        # Выполняем поиск и замену
        print(f"\nПоиск файлов с культурой '{culture}'...")
        print(f"Установка значения популяции: {new_value}")
        
        processed, changed, replacements = find_and_replace_population(culture, str(new_value))
        
        # Результаты
        print(f"\nРезультаты:")
        print(f"  Найдено файлов с культурой: {processed}")
        print(f"  Изменено файлов: {changed}")
        print(f"  Всего замен: {replacements}")

def quick_mode():
    """
    Быстрый режим - для запуска с аргументами командной строки
    """
    if len(sys.argv) < 3:
        print("Использование:")
        print("  python population_replace.py [культура] [число]")
        print()
        print("Примеры:")
        print("  python population_replace.py flemish 1000")
        print("  python population_replace.py french 2500")
        return
    
    culture = sys.argv[1]
    value_str = sys.argv[2]
    
    if not value_str.isdigit():
        print(f"Ошибка: '{value_str}' не является числом")
        return
    
    print(f"Замена популяции для культуры: {culture}")
    print(f"Новое значение: {value_str}")
    
    processed, changed, replacements = find_and_replace_population(culture, value_str)
    
    print(f"\nГотово!")
    print(f"Найдено файлов: {processed}")
    print(f"Изменено файлов: {changed}")
    print(f"Всего замен: {replacements}")

def batch_mode():
    """
    Пакетный режим - обработка нескольких культур
    """
    print("=== ПАКЕТНАЯ ОБРАБОТКА ===")
    print("Введите культуры и значения в формате:")
    print("  культура1=число1 культура2=число2 ...")
    print()
    print("Пример:")
    print("  flemish=1000 french=2500 german=1500")
    print()
    
    while True:
        user_input = input("Введите данные или 'exit' для выхода: ").strip()
        
        if user_input.lower() in ['exit', 'quit', '0']:
            break
        
        if not user_input:
            continue
        
        # Разбираем ввод
        items = user_input.split()
        total_processed = 0
        total_changed = 0
        total_replacements = 0
        
        for item in items:
            if '=' not in item:
                print(f"Пропускаем '{item}': неверный формат")
                continue
            
            culture, value_str = item.split('=', 1)
            
            if not value_str.isdigit():
                print(f"Пропускаем '{culture}': '{value_str}' не число")
                continue
            
            print(f"\nОбработка культуры: {culture} = {value_str}")
            processed, changed, replacements = find_and_replace_population(culture.strip(), value_str)
            
            total_processed += processed
            total_changed += changed
            total_replacements += replacements
        
        print(f"\nИтоги пакетной обработки:")
        print(f"  Всего обработано культур: {len(items)}")
        print(f"  Всего найдено файлов: {total_processed}")
        print(f"  Всего изменено файлов: {total_changed}")
        print(f"  Всего замен: {total_replacements}")

if __name__ == "__main__":
    # Проверяем режим работы
    if len(sys.argv) > 1:
        if sys.argv[1] == "--batch" or sys.argv[1] == "-b":
            batch_mode()
        else:
            quick_mode()
    else:
        # Интерактивный режим
        try:
            main_loop()
        except KeyboardInterrupt:
            print("\n\nПрервано пользователем.")
        except Exception as e:
            print(f"\nНепредвиденная ошибка: {e}")
            input("Нажмите Enter для выхода...")