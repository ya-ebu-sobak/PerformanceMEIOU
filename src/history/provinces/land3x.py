import os
import re

def replace_triggered_modifier_in_specific_files():
    # Запрашиваем у пользователя номера файлов
    input_numbers = input("Введите номера файлов через пробел (например: 87 880 2386): ").strip()
    
    if not input_numbers:
        print("Не введены номера файлов!")
        return
    
    # Разделяем ввод на номера
    numbers = input_numbers.split()
    
    # Получаем текущую директорию
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Список всех txt файлов в папке
    all_txt_files = [f for f in os.listdir(current_dir) if f.endswith('.txt')]
    
    # Счетчики
    files_processed = 0
    files_not_found = []
    files_no_modifier = []
    
    for number in numbers:
        # Ищем файл, который точно соответствует номеру
        matching_files = []
        
        for filename in all_txt_files:
            # Варианты имен файлов:
            # 1. "87 - Flandres.txt"
            # 2. "87-Flandres.txt"
            # 3. "87_Flandres.txt"
            # 4. "87 Flandres.txt"
            
            # Разделяем имя файла на части
            name_without_ext = os.path.splitext(filename)[0]
            
            # Проверяем, начинается ли имя с номера (точное совпадение)
            if (name_without_ext.startswith(f"{number} - ") or 
                name_without_ext.startswith(f"{number}-") or
                name_without_ext.startswith(f"{number}_") or
                name_without_ext.startswith(f"{number} ")):
                
                # Убедимся, что следующий символ после номера не цифра (чтобы 87 не находило 872)
                if len(name_without_ext) > len(number):
                    next_char = name_without_ext[len(number)]
                    if next_char.isdigit():
                        # Если следующий символ цифра, значит это не точное совпадение (например, 872)
                        continue
                
                matching_files.append(filename)
        
        if not matching_files:
            files_not_found.append(number)
            continue
        
        # Берем первый найденный файл (должен быть только один)
        filename = matching_files[0]
        filepath = os.path.join(current_dir, filename)
        
        try:
            # Пытаемся открыть файл с разными кодировками
            content = None
            file_encoding = None
            encodings = ['utf-8', 'utf-8-sig', 'cp1251', 'cp1252', 'latin-1', 'iso-8859-1']
            
            for encoding in encodings:
                try:
                    with open(filepath, 'r', encoding=encoding) as file:
                        content = file.read()
                    file_encoding = encoding
                    break
                except UnicodeDecodeError:
                    continue
            
            if content is None:
                # Если не удалось прочитать с помощью стандартных кодировок, пробуем бинарный режим
                try:
                    with open(filepath, 'rb') as file:
                        content_bytes = file.read()
                    
                    # Пробуем декодировать
                    for encoding in encodings:
                        try:
                            content = content_bytes.decode(encoding)
                            file_encoding = encoding
                            break
                        except UnicodeDecodeError:
                            continue
                    
                    if content is None:
                        # Последняя попытка - замена ошибок
                        content = content_bytes.decode('utf-8', errors='replace')
                        file_encoding = 'utf-8'
                except Exception as e:
                    print(f"✗ Ошибка при чтении файла {filename}: {str(e)}")
                    continue
            
            # Ищем и заменяем land2x на land3x в строке add_province_triggered_modifier
            # Шаблон для поиска: add_province_triggered_modifier = land2x
            # с учетом возможных пробелов
            
            # Паттерн 1: точное соответствие
            pattern1 = re.compile(r'(add_province_triggered_modifier\s*=\s*)land2x\b', re.IGNORECASE)
            
            # Паттерн 2: land2x в кавычках
            pattern2 = re.compile(r'(add_province_triggered_modifier\s*=\s*)"land2x"', re.IGNORECASE)
            
            # Выполняем замену
            original_content = content
            content, count1 = pattern1.subn(r'\1land3x', content)
            content, count2 = pattern2.subn(r'\1"land3x"', content)
            
            total_replacements = count1 + count2
            
            if total_replacements > 0:
                # Сохраняем изменения
                try:
                    with open(filepath, 'w', encoding=file_encoding) as file:
                        file.write(content)
                    
                    print(f"✓ Заменено {total_replacements} модификаторов в файле: {filename}")
                    files_processed += 1
                    
                    # Показываем замененные строки
                    lines_before = original_content.split('\n')
                    lines_after = content.split('\n')
                    
                    for i, (line_before, line_after) in enumerate(zip(lines_before, lines_after)):
                        if line_before != line_after and ('land2x' in line_before.lower() or 'land3x' in line_after.lower()):
                            print(f"  Строка {i+1}: {line_before.strip()} -> {line_after.strip()}")
                            
                except Exception as e:
                    print(f"✗ Ошибка при записи файла {filename}: {str(e)}")
                    continue
            else:
                print(f"✗ Модификатор land2x не найден в файле: {filename}")
                files_no_modifier.append(filename)
                
        except Exception as e:
            print(f"✗ Ошибка при обработке файла {filename}: {str(e)}")
    
    # Выводим итоги
    print(f"\n{'='*60}")
    print("ОБРАБОТКА ЗАВЕРШЕНА")
    print(f"{'='*60}")
    
    if files_processed > 0:
        print(f"✓ Успешно обработано файлов: {files_processed}")
    
    if files_no_modifier:
        print(f"✗ Модификатор land2x не найден в файлах:")
        for f in files_no_modifier:
            print(f"  - {f}")
    
    if files_not_found:
        print(f"✗ Не найдены файлы для номеров:")
        for n in files_not_found:
            print(f"  - {n}")
    
    print(f"{'='*60}")

def find_files_by_number():
    """Вспомогательная функция для поиска файлов по номеру"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    all_txt_files = [f for f in os.listdir(current_dir) if f.endswith('.txt')]
    
    print("\nДоступные файлы в папке:")
    print("-" * 40)
    
    for filename in sorted(all_txt_files):
        # Извлекаем номер из начала имени файла
        match = re.match(r'^(\d+)', filename)
        if match:
            number = match.group(1)
            print(f"{number}: {filename}")
    
    print("-" * 40)

if __name__ == "__main__":
    print("Замена 'add_province_triggered_modifier = land2x' на 'land3x'")
    print(f"{'='*60}")
    
    # Показать доступные файлы
    show_files = input("Показать доступные файлы в папке? (y/n): ").strip().lower()
    if show_files == 'y':
        find_files_by_number()
        print()
    
    replace_triggered_modifier_in_specific_files()