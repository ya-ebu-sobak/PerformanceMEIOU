import re
import os
import sys

def find_and_replace_urban_population(culture):
    """
    Ищет файлы с указанной культурой и заменяет urban_population на 0.000 после 100.1.1
    """
    # Регулярные выражения для поиска
    culture_pattern = re.compile(rf'culture\s*=\s*{culture}', re.IGNORECASE)
    date_pattern = re.compile(r'^\s*100\.1\.1')
    
    # Паттерн для замены только urban population (с поддержкой дробных чисел)
    urban_pattern = re.compile(
        r'(\s*set_key\s*=\s*{\s*lhs\s*=\s*starting_urban_pop_1350\s*value\s*=\s*)(\d+(?:\.\d+)?)',
        re.IGNORECASE
    )
    
    # Счётчики
    processed_files = 0
    changed_files = 0
    total_replacements = 0
    
    print(f"Поиск файлов с культурой: {culture}")
    print("Изменение urban_population на: 0.000")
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
                
                # Заменяем только urban population в найденном блоке
                file_changed = False
                file_replacements = 0
                
                for i in range(start_index, min(end_index, len(lines))):
                    line = lines[i]
                    
                    # Заменяем только urban population (оставляем rural без изменений)
                    if urban_pattern.search(line):
                        new_line = urban_pattern.sub(r'\g<1>0.000', line)
                        if new_line != line:
                            lines[i] = new_line
                            file_changed = True
                            file_replacements += 1
                            print(f"  Замена в {filename}: {line.strip()} -> {new_line.strip()}")
                
                # Если были изменения, сохраняем файл
                if file_changed:
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.writelines(lines)
                    
                    changed_files += 1
                    total_replacements += file_replacements
                    print(f"✓ {filename}: {file_replacements} замен(ы)")
                else:
                    # Проверяем, есть ли вообще urban_pop_1350 в файле
                    has_urban_pop = False
                    for line in lines:
                        if 'starting_urban_pop_1350' in line.lower():
                            has_urban_pop = True
                            break
                    
                    if has_urban_pop:
                        print(f"○ {filename}: культура и блок найдены, но urban_pop_1350 уже 0.000 или не найден")
                    else:
                        print(f"○ {filename}: культура и блок найдены, но нет строки starting_urban_pop_1350")
            
            except Exception as e:
                print(f"✗ {filename}: ошибка - {str(e)[:50]}")
    
    return processed_files, changed_files, total_replacements

def main_loop():
    """
    Основной цикл работы скрипта
    """
    print("=" * 70)
    print("=== ЗАМЕНА URBAN POPULATION ДЛЯ КУЛЬТУР ===")
    print("=" * 70)
    print()
    print("Этот скрипт ищет файлы с определённой культурой")
    print("и заменяет ТОЛЬКО urban_population на 0.000 после даты 100.1.1")
    print("Rural population остаётся без изменений!")
    print()
    print("ЗАМЕНЯЕМЫЕ СТРОКИ:")
    print("  set_key = { lhs = starting_urban_pop_1350 value = ЛЮБОЕ_ЧИСЛО }")
    print("       ↓↓↓")
    print("  set_key = { lhs = starting_urban_pop_1350 value = 0.000 }")
    print()
    print("НЕИЗМЕНЯЕМЫЕ СТРОКИ:")
    print("  set_key = { lhs = starting_rural_pop_1350 value = ... } - остаётся как есть")
    print()
    print("УСЛОВИЯ ЗАМЕНЫ:")
    print("  1. Файл должен содержать указанную культуру (culture = ...)")
    print("  2. Замена происходит только в блоке после 100.1.1")
    print("  3. Заменяется ТОЛЬКО urban_pop_1350, rural_pop_1350 не меняется")
    print("  4. Urban_pop всегда меняется на 0.000 (три нуля после точки)")
    print()
    print("ФОРМАТ ВВОДА:")
    print("  [название культуры]")
    print()
    print("ПРИМЕРЫ:")
    print("  flemish        → найдет culture = flemish, заменит urban_pop на 0.000")
    print("  french         → найдет culture = french, заменит urban_pop на 0.000")
    print("  german         → найдет culture = german, заменит urban_pop на 0.000")
    print("  english        → найдет culture = english, заменит urban_pop на 0.000")
    print()
    print("Для выхода введите: exit, quit или 0")
    print("=" * 70)
    
    while True:
        print()
        print("-" * 50)
        
        # Запрос ввода
        user_input = input("Введите название культуры: ").strip()
        
        # Проверка на выход
        if user_input.lower() in ['exit', 'quit', 'выход', '0']:
            print("\nВыход из программы...")
            break
        
        if not user_input:
            print("Ошибка: не введена культура")
            continue
        
        culture = user_input
        
        # Выполняем поиск и замену
        print(f"\nПоиск файлов с культурой '{culture}'...")
        print("Замена urban_population на 0.000...")
        
        processed, changed, replacements = find_and_replace_urban_population(culture)
        
        # Результаты
        print(f"\n" + "=" * 50)
        print("РЕЗУЛЬТАТЫ:")
        print(f"  Найдено файлов с культурой: {processed}")
        print(f"  Изменено файлов: {changed}")
        print(f"  Всего замен urban_pop на 0.000: {replacements}")
        
        if changed > 0:
            print(f"\n✓ Успешно заменено urban_population на 0.000 в {changed} файлах")
        else:
            print(f"\n○ Файлы с культурой '{culture}' найдены, но urban_population не изменён")
        
        print("=" * 50)

def quick_mode():
    """
    Быстрый режим - для запуска с аргументами командной строки
    """
    if len(sys.argv) < 2:
        print("Использование:")
        print("  python urban_zero.py [культура]")
        print()
        print("Примеры:")
        print("  python urban_zero.py flemish")
        print("  python urban_zero.py french")
        print("  python urban_zero.py german english")  # Несколько культур через пробел
        return
    
    # Обрабатываем все культуры из аргументов
    cultures = sys.argv[1:]
    
    total_processed = 0
    total_changed = 0
    total_replacements = 0
    
    for culture in cultures:
        print(f"\n" + "=" * 50)
        print(f"Обработка культуры: {culture}")
        print("=" * 50)
        
        processed, changed, replacements = find_and_replace_urban_population(culture)
        
        total_processed += processed
        total_changed += changed
        total_replacements += replacements
    
    # Общие результаты
    print(f"\n" + "=" * 50)
    print("ИТОГОВЫЕ РЕЗУЛЬТАТЫ:")
    print(f"  Всего обработано культур: {len(cultures)}")
    print(f"  Всего найдено файлов с культурами: {total_processed}")
    print(f"  Всего изменено файлов: {total_changed}")
    print(f"  Всего замен urban_pop на 0.000: {total_replacements}")
    print("=" * 50)

def batch_mode():
    """
    Пакетный режим - обработка нескольких культур из файла
    """
    print("=== ПАКЕТНЫЙ РЕЖИМ ===")
    print("Введите названия культур через пробел:")
    print("Пример: flemish french german english")
    print()
    
    while True:
        user_input = input("Введите культуры или 'exit' для выхода: ").strip()
        
        if user_input.lower() in ['exit', 'quit', '0']:
            break
        
        if not user_input:
            continue
        
        cultures = user_input.split()
        
        total_processed = 0
        total_changed = 0
        total_replacements = 0
        
        for culture in cultures:
            print(f"\n--- Обработка культуры: {culture} ---")
            processed, changed, replacements = find_and_replace_urban_population(culture)
            
            total_processed += processed
            total_changed += changed
            total_replacements += replacements
        
        print(f"\n" + "=" * 50)
        print("ИТОГИ ПАКЕТНОЙ ОБРАБОТКИ:")
        print(f"  Обработано культур: {len(cultures)}")
        print(f"  Найдено файлов: {total_processed}")
        print(f"  Изменено файлов: {total_changed}")
        print(f"  Всего замен: {total_replacements}")
        print("=" * 50)

def show_examples():
    """
    Показать примеры файлов
    """
    print("\nПРИМЕРЫ ФАЙЛОВ ДО И ПОСЛЕ ОБРАБОТКИ:")
    print("-" * 60)
    print("ДО:")
    print("  culture = flemish")
    print("  # ... другие строки ...")
    print("  100.1.1 = {")
    print("    # ... другие параметры ...")
    print("    set_key = { lhs = starting_rural_pop_1350 value = 50.143 }")
    print("    set_key = { lhs = starting_urban_pop_1350 value = 10.500 }")
    print("  }")
    print()
    print("ПОСЛЕ:")
    print("  culture = flemish")
    print("  # ... другие строки ...")
    print("  100.1.1 = {")
    print("    # ... другие параметры ...")
    print("    set_key = { lhs = starting_rural_pop_1350 value = 50.143 }  ← НЕ ИЗМЕНИЛОСЬ")
    print("    set_key = { lhs = starting_urban_pop_1350 value = 0.000 }   ← ИЗМЕНИЛОСЬ")
    print("  }")
    print("-" * 60)

if __name__ == "__main__":
    # Показываем примеры при запуске
    show_examples()
    
    # Проверяем режим работы
    if len(sys.argv) > 1:
        if sys.argv[1] == "--batch" or sys.argv[1] == "-b":
            batch_mode()
        elif sys.argv[1] == "--help" or sys.argv[1] == "-h":
            print("Доступные режимы:")
            print("  python urban_zero.py [культура1] [культура2] ...  - быстрая обработка")
            print("  python urban_zero.py --batch                      - пакетный режим")
            print("  python urban_zero.py                              - интерактивный режим")
            print("  python urban_zero.py --help                       - справка")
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