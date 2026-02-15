import os
import sys

def modify_files(codes, new_culture):
    """Изменяет файлы согласно заданным кодам"""
    files = os.listdir('.')
    
    # Список кодировок для попытки открытия
    encodings = ['utf-8', 'windows-1252', 'cp1252', 'iso-8859-1', 'latin-1']
    
    for code in codes:
        code_upper = code.upper()
        matching_files = [f for f in files if f.startswith(f"{code_upper} - ") and f.endswith('.txt')]
        
        if not matching_files:
            print(f"Файл для кода {code_upper} не найден")
            continue
            
        filename = matching_files[0]
        print(f"Обработка файла: {filename}")
        
        lines = None
        used_encoding = None
        
        # Пробуем разные кодировки
        for encoding in encodings:
            try:
                with open(filename, 'r', encoding=encoding, errors='replace') as file:
                    lines = file.readlines()
                used_encoding = encoding
                print(f"  Использована кодировка: {encoding}")
                break
            except Exception:
                continue
        
        if lines is None:
            print(f"  ✗ Не удалось открыть файл {filename} ни с одной кодировкой")
            continue
        
        # Проверяем, были ли изменения
        modified = False
        new_lines = []
        
        for line in lines:
            # Меняем строку primary_culture
            if line.strip().startswith('primary_culture ='):
                new_lines.append(f'primary_culture = {new_culture}\n')
                modified = True
            # Пропускаем строку add_accepted_culture
            elif line.strip().startswith('add_accepted_culture ='):
                modified = True
                continue
            else:
                new_lines.append(line)
        
        # Записываем изменения (сохраняем в UTF-8)
        if modified:
            try:
                with open(filename, 'w', encoding='utf-8', errors='replace') as file:
                    file.writelines(new_lines)
                print(f"  ✓ Файл {filename} успешно изменен и сохранен в UTF-8")
            except Exception as e:
                print(f"  ✗ Ошибка при записи файла {filename}: {str(e)}")
        else:
            print(f"  ⓘ В файле {filename} не найдены целевые строки")

def main():
    print("=== Скрипт изменения культур ===")
    
    # Ввод кодов
    codes_input = input("Введите коды через пробел (например, ALC ANZ ABZ): ").strip()
    if not codes_input:
        print("Ошибка: не введены коды")
        sys.exit(1)
    
    codes = codes_input.split()
    
    # Ввод нового значения культуры
    new_culture = input("Введите новое значение для primary_culture: ").strip()
    if not new_culture:
        print("Ошибка: не введено значение культуры")
        sys.exit(1)
    
    print(f"\nКоды для обработки: {', '.join(codes)}")
    print(f"Новое значение культуры: {new_culture}")
    
    # Подтверждение
    confirm = input("\nПродолжить? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Операция отменена")
        return
    
    # Выполнение изменений
    print("\n" + "="*50)
    modify_files(codes, new_culture)
    print("="*50)
    print("\nОбработка завершена!")

if __name__ == "__main__":
    main()