import re
import os
import sys

def find_files_by_numbers(file_numbers):
    """Находит файлы по номерам (точное совпадение)"""
    found_files = []
    
    for file_number in file_numbers:
        for root, dirs, files in os.walk('.'):
            for file in files:
                name_without_ext = os.path.splitext(file)[0]
                parts = re.split(r'[\s\-_\.]+', name_without_ext)
                
                if file_number in parts:
                    full_path = os.path.join(root, file)
                    if full_path not in found_files:
                        found_files.append(full_path)
    
    return found_files

def process_file_content(content):
    """
    Обрабатывает содержимое файла:
    Добавляет set_province_flag = fur_medium после строки 450.1.1 = {
    Если 450.1.1 = { не найдено, ищет 200.1.1 = { и добавляет после неё
    """
    lines = content.split('\n')
    result_lines = []
    
    i = 0
    found_target_line = False
    
    while i < len(lines):
        line = lines[i]
        result_lines.append(line)
        
        # Проверяем, не нашли ли мы уже целевую строку
        if not found_target_line:
            # Если нашли строку 450.1.1 = {
            if '450.1.1 = {' in line:
                # Определяем отступ текущей строки
                indent = len(line) - len(line.lstrip())
                
                # Проверяем следующие строки, чтобы не добавлять дубликат
                has_flag = False
                j = i + 1
                
                # Ищем в следующих строках (пока не закончится блок)
                while j < len(lines):
                    next_line = lines[j]
                    next_indent = len(next_line) - len(next_line.lstrip())
                    
                    # Если следующий элемент на том же уровне вложенности или выше - блок закончился
                    if next_indent <= indent and '}' not in next_line:
                        break
                    
                    # Если нашли флаг fur_high с правильным отступом
                    if ('set_province_flag = fur_medium' in next_line and 
                        next_indent == indent + 4):
                        has_flag = True
                        break
                    
                    # Если нашли закрывающую скобку на том же уровне
                    if next_indent == indent and '}' in next_line:
                        break
                        
                    j += 1
                
                # Если флага fur_high нет, добавляем его
                if not has_flag:
                    result_lines.append(' ' * (indent + 4) + 'set_province_flag = fur_medium')
                
                found_target_line = True
                
            # Если нашли строку 200.1.1 = { (и ещё не нашли 450.1.1)
            elif '200.1.1 = {' in line:
                # Определяем отступ текущей строки
                indent = len(line) - len(line.lstrip())
                
                # Проверяем следующие строки, чтобы не добавлять дубликат
                has_flag = False
                j = i + 1
                
                # Ищем в следующих строках (пока не закончится блок)
                while j < len(lines):
                    next_line = lines[j]
                    next_indent = len(next_line) - len(next_line.lstrip())
                    
                    # Если следующий элемент на том же уровне вложенности или выше - блок закончился
                    if next_indent <= indent and '}' not in next_line:
                        break
                    
                    # Если нашли флаг fur_high с правильным отступом
                    if ('set_province_flag = fur_medium' in next_line and 
                        next_indent == indent + 4):
                        has_flag = True
                        break
                    
                    # Если нашли закрывающую скобку на том же уровне
                    if next_indent == indent and '}' in next_line:
                        break
                        
                    j += 1
                
                # Если флага fur_high нет, добавляем его
                if not has_flag:
                    result_lines.append(' ' * (indent + 4) + 'set_province_flag = fur_medium')
                
                found_target_line = True
        
        i += 1
    
    return '\n'.join(result_lines)

def process_file(file_path):
    """Обрабатывает один файл"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        original_content = content
        
        # Обрабатываем содержимое
        new_content = process_file_content(content)
        
        # Если содержимое изменилось, сохраняем файл
        if new_content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True
        
        return False
    
    except Exception as e:
        print(f"✗ Ошибка при обработке {os.path.basename(file_path)}: {e}")
        return False

def main_loop():
    """Основной цикл работы скрипта"""
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("=" * 80)
    print("=== ДОБАВЛЕНИЕ ФЛАГА FUR_HIGH В ФАЙЛАХ ПО НОМЕРУ ===")
    print("=" * 80)
    
    print("\n📋 ФОРМАТ ВВОДА:")
    print("  [НОМЕРА ФАЙЛОВ через пробел]")
    print()
    print("📝 ПРИМЕРЫ:")
    print("  338           - найдет файл '338 - Arzew.txt'")
    print("  215 350 2865  - найдет файлы '215 - Castilla La Vieja.txt', '350 - Granada.txt', '2865 - Tibet.txt'")
    print("  88 2310 337   - найдет файлы '88 - Artoys.txt', '2310 - Cadiz.txt', '337 - Oran.txt'")
    print()
    print("🔧 ВЫПОЛНЯЕМЫЕ ДЕЙСТВИЯ В НАЙДЕННЫХ ФАЙЛАХ:")
    print("  • После строки '450.1.1 = {' добавляет 'set_province_flag = fur_medium'")
    print("  • Если нет '450.1.1 = {', ищет '200.1.1 = {' и добавляет после неё")
    print("  • Сохраняет правильные отступы")
    print("  • Не добавляет дубликаты")
    print("  • Все остальные строки остаются без изменений")
    print()
    print("🔍 ПОИСК ФАЙЛОВ:")
    print("  • 338 найдет '338 - Arzew.txt', но не '3380 - Test.txt'")
    print("  • Ищет файлы в текущей папке и всех подпапках")
    print("  • Можно указывать несколько номеров через пробел")
    print()
    print("🚪 ДЛЯ ВЫХОДА введите: exit, quit или 0")
    print("=" * 80)
    
    while True:
        print("\n" + "-" * 80)
        
        # Запрос ввода номеров файлов
        user_input = input("Введите номера файлов через пробел (например: 338 215 350): ").strip()
        
        # Проверка на выход
        if user_input.lower() in ['exit', 'quit', 'выход', '0']:
            print("\n👋 Выход из программы...")
            break
        
        if not user_input:
            print("❌ Ошибка: не введены номера файлов")
            continue
        
        # Разделяем ввод на отдельные номера
        file_numbers = [num.strip() for num in user_input.split() if num.strip()]
        
        if not file_numbers:
            print("❌ Ошибка: не введены номера файлов")
            continue
        
        print(f"\n🔍 Поиск файлов с номерами: {', '.join(file_numbers)}...")
        
        # Находим файлы по номерам
        found_files = find_files_by_numbers(file_numbers)
        
        if not found_files:
            print(f"❌ Файлы с указанными номерами не найдены")
            continue
        
        print(f"✅ Найдено файлов: {len(found_files)}")
        print("🔄 Начинаю обработку...")
        
        # Обрабатываем найденные файлы
        changed_files = []
        
        for i, file_path in enumerate(found_files, 1):
            changed = process_file(file_path)
            if changed:
                changed_files.append(file_path)
                print(f"✓ [{i}/{len(found_files)}] {os.path.basename(file_path)}: добавлен флаг fur_high")
            else:
                print(f"○ [{i}/{len(found_files)}] {os.path.basename(file_path)}: без изменений (флаг уже есть или нет строк 450.1.1/200.1.1)")
        
        # Результаты
        print(f"\n✅ ОБРАБОТКА ЗАВЕРШЕНА!")
        print(f"   📊 Всего найдено файлов: {len(found_files)}")
        print(f"   📝 Изменено файлов: {len(changed_files)}")
        
        if changed_files:
            print(f"\n📋 Изменённые файлы:")
            for file_path in changed_files[:15]:
                print(f"   • {os.path.basename(file_path)}")
            
            if len(changed_files) > 15:
                print(f"   • ... и еще {len(changed_files) - 15} файлов")

def command_line_mode():
    """Режим командной строки"""
    if len(sys.argv) < 2:
        print("Использование:")
        print("  python script.py [номера файлов через пробел]")
        print()
        print("Примеры:")
        print("  python script.py 338")
        print("  python script.py 215 350 2865")
        print("  python script.py 88 2310 337 450")
        print()
        return
    
    file_numbers = sys.argv[1:]
    
    print(f"🔍 Поиск файлов с номерами: {', '.join(file_numbers)}...")
    
    found_files = find_files_by_numbers(file_numbers)
    
    if not found_files:
        print(f"❌ Файлы с указанными номерами не найдены")
        return
    
    print(f"✅ Найдено файлов: {len(found_files)}")
    print("🔄 Начинаю обработку...")
    
    changed_files = []
    
    for i, file_path in enumerate(found_files, 1):
        changed = process_file(file_path)
        if changed:
            changed_files.append(file_path)
            print(f"✓ [{i}/{len(found_files)}] {os.path.basename(file_path)}: добавлен флаг fur_high")
    
    print(f"\n✅ Готово!")
    print(f"   📊 Всего найдено файлов: {len(found_files)}")
    print(f"   📝 Изменено файлов: {len(changed_files)}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command_line_mode()
    else:
        try:
            main_loop()
        except KeyboardInterrupt:
            print("\n\n👋 Прервано пользователем. Выход...")
        except Exception as e:
            print(f"\n❌ Непредвиденная ошибка: {e}")
            input("Нажмите Enter для выхода...")