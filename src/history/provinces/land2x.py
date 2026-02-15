import os
import re

def add_triggered_modifier_to_files():
    # Строка для вставки
    modifier_line = "    add_province_triggered_modifier = land2x"
    
    # Получаем текущую директорию
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Регулярное выражение для поиска строк вида число.число.число = {
    # Игнорирует строки, начинающиеся с #
    pattern = re.compile(r'^\s*(\d+\.\d+\.\d+)\s*=\s*{')
    
    # Список кодировок для попытки чтения файла
    encodings = ['utf-8', 'utf-8-sig', 'cp1251', 'cp1252', 'latin-1', 'iso-8859-1']
    
    # Статистика
    files_processed = 0
    files_skipped = 0
    errors = 0
    
    for filename in os.listdir(current_dir):
        if not filename.endswith('.txt'):
            continue
            
        filepath = os.path.join(current_dir, filename)
        
        # Пытаемся прочитать файл с разными кодировками
        lines = None
        file_encoding = None
        
        for encoding in encodings:
            try:
                with open(filepath, 'r', encoding=encoding) as file:
                    lines = file.readlines()
                file_encoding = encoding
                break
            except UnicodeDecodeError:
                continue
            except Exception as e:
                print(f"Ошибка при чтении файла {filename} с кодировкой {encoding}: {str(e)}")
                continue
        
        if lines is None:
            # Если не удалось прочитать стандартными способами, пробуем бинарный режим
            try:
                with open(filepath, 'rb') as file:
                    content_bytes = file.read()
                
                # Пробуем декодировать с разными кодировками
                for encoding in encodings:
                    try:
                        content = content_bytes.decode(encoding)
                        lines = content.splitlines(keepends=True)
                        file_encoding = encoding
                        break
                    except UnicodeDecodeError:
                        continue
                
                if lines is None:
                    # Последняя попытка - замена ошибок
                    content = content_bytes.decode('utf-8', errors='replace')
                    lines = content.splitlines(keepends=True)
                    file_encoding = 'utf-8'
            except Exception as e:
                print(f"✗ Не удалось прочитать файл {filename}: {str(e)}")
                errors += 1
                continue
        
        # Флаг, чтобы вставить только один раз
        inserted = False
        new_lines = []
        
        for i, line in enumerate(lines):
            new_lines.append(line)
            
            # Если еще не вставляли и строка не начинается с #
            if not inserted and not line.strip().startswith('#'):
                match = pattern.match(line)
                if match:
                    # Вставляем строку после найденной строки
                    new_lines.append(modifier_line + '\n')
                    inserted = True
                    print(f"✓ Добавлен модификатор в файл: {filename} (после строки {match.group(1)})")
        
        # Если была вставка, перезаписываем файл
        if inserted:
            try:
                # Пытаемся сохранить в той же кодировке, в которой читали
                # Если не получится, сохраняем в UTF-8
                try:
                    with open(filepath, 'w', encoding=file_encoding) as file:
                        file.writelines(new_lines)
                except:
                    with open(filepath, 'w', encoding='utf-8') as file:
                        file.writelines(new_lines)
                
                files_processed += 1
            except Exception as e:
                print(f"✗ Ошибка при записи файла {filename}: {str(e)}")
                errors += 1
        else:
            files_skipped += 1
            print(f"✗ Не найдено подходящих строк в файле: {filename}")

    # Выводим статистику
    print(f"\n{'='*50}")
    print("ОБРАБОТКА ЗАВЕРШЕНА")
    print(f"{'='*50}")
    print(f"Обработано файлов: {files_processed}")
    print(f"Пропущено файлов (не найдены целевые строки): {files_skipped}")
    print(f"Ошибок при обработке: {errors}")
    print(f"{'='*50}")

if __name__ == "__main__":
    print("Добавление 'add_province_triggered_modifier = land2x' в файлы...")
    print(f"{'='*50}")
    add_triggered_modifier_to_files()