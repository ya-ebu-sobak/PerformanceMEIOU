import re
import os
import sys
import random

def find_files_by_number(file_numbers):
    """Находит файлы по номеру (точное совпадение)"""
    found_files = []
    
    for number in file_numbers:
        for root, dirs, files in os.walk('.'):
            for file in files:
                name_without_ext = os.path.splitext(file)[0]
                parts = re.split(r'[\s\-_\.]+', name_without_ext)
                
                if number in parts:
                    full_path = os.path.join(root, file)
                    if full_path not in found_files:
                        found_files.append(full_path)
    
    return found_files

def process_file_content(content):
    """
    Обрабатывает содержимое файла:
    1. Меняет value в set_key для starting_urban_pop_1350 на случайное число 7.000-15.000
    2. Добавляет set_province_flag = TN_Minor после строки 450.1.1 = {
    """
    # 1. Замена значения в set_key для starting_urban_pop_1350
    # Ищем блоки set_key с starting_urban_pop_1350
    def replace_set_key_value(match):
        # Генерируем случайное число от 7.000 до 15.000 с тремя знаками после точки
        random_value = round(random.uniform(7.000, 15.000), 3)
        formatted_value = f"{random_value:.3f}"
        
        # Получаем весь совпавший текст
        full_match = match.group(0)
        
        # Заменяем значение в тексте
        # Ищем pattern value = число и заменяем на value = formatted_value
        return re.sub(
            r'(value\s*=\s*)[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?',
            r'\g<1>' + formatted_value,
            full_match,
            flags=re.IGNORECASE
        )
    
    # Ищем блоки set_key содержащие starting_urban_pop_1350
    # Используем более простое регулярное выражение
    pattern = re.compile(
        r'set_key\s*=\s*\{[^}]*?lhs\s*=\s*starting_urban_pop_1350[^}]*?\}',
        re.IGNORECASE | re.DOTALL
    )
    
    # Заменяем все найденные блоки
    content = pattern.sub(replace_set_key_value, content)
    
    # 2. Добавление set_province_flag = TN_Minor после строки 450.1.1 = {
    lines = content.split('\n')
    result_lines = []
    
    i = 0
    while i < len(lines):
        line = lines[i]
        result_lines.append(line)
        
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
                
                # Если нашли такой же флаг с правильным отступом
                if ('set_province_flag = TN_Minor' in next_line and 
                    next_indent == indent + 4):
                    has_flag = True
                    break
                
                # Если нашли закрывающую скобку на том же уровне
                if next_indent == indent and '}' in next_line:
                    break
                    
                j += 1
            
            # Если флага нет, добавляем его
            if not has_flag:
                result_lines.append(' ' * (indent + 4) + 'set_province_flag = TN_Minor')
        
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
    
    print("=" * 70)
    print("=== ЗАМЕНА ЗНАЧЕНИЙ В ФАЙЛАХ ПО НОМЕРУ ===")
    print("=" * 70)
    
    print("\n📋 ФОРМАТ ВВОДА:")
    print("  [НОМЕРА ФАЙЛОВ через пробел]")
    print()
    print("📝 ПРИМЕРЫ:")
    print("  88 2310 350      - найдет файлы 88 - Artoys.txt, 2310 - Cadiz.txt")
    print("  100 200          - найдет файлы с номерами 100 и 200")
    print()
    print("🔧 ВЫПОЛНЯЕМЫЕ ДЕЙСТВИЯ В НАЙДЕННЫХ ФАЙЛАХ:")
    print()
    print("  1. Замена значения в set_key для starting_urban_pop_1350:")
    print("     • set_key = { lhs = starting_urban_pop_1350 value = X }")
    print("     • X → случайное число от 7.000 до 15.000")
    print("     • Формат: три цифры после точки (например: 12.345)")
    print()
    print("  2. Добавление флага после строки 450.1.1 = {:")
    print("     • Добавляет: set_province_flag = TN_Minor")
    print("     • Сохраняет правильные отступы")
    print("     • Не добавляет, если флаг уже есть")
    print()
    print("🔍 ПОИСК ФАЙЛОВ:")
    print("  • 88 найдет '88 - Artoys.txt', но не '888 - Test.txt'")
    print("  • Ищет файлы в текущей папке и всех подпапках")
    print()
    print("🚪 ДЛЯ ВЫХОДА введите: exit, quit или 0")
    print("=" * 70)
    
    while True:
        print("\n" + "-" * 70)
        
        # Запрос ввода номеров файлов
        user_input = input("Введите номера файлов (например: 88 2310 350): ").strip()
        
        # Проверка на выход
        if user_input.lower() in ['exit', 'quit', 'выход', '0']:
            print("\n👋 Выход из программы...")
            break
        
        if not user_input:
            print("❌ Ошибка: не введены номера файлов")
            continue
        
        # Разделяем на отдельные номера
        file_numbers = [num.strip() for num in user_input.split() if num.strip()]
        
        print(f"\n🔍 Поиск файлов с номерами: {', '.join(file_numbers)}...")
        
        # Находим файлы по номерам
        found_files = find_files_by_number(file_numbers)
        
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
                print(f"✓ [{i}/{len(found_files)}] {os.path.basename(file_path)}: изменён")
            else:
                print(f"○ [{i}/{len(found_files)}] {os.path.basename(file_path)}: без изменений")
        
        # Результаты
        print(f"\n✅ ОБРАБОТКА ЗАВЕРШЕНА!")
        print(f"   📊 Всего найдено файлов: {len(found_files)}")
        print(f"   📝 Изменено файлов: {len(changed_files)}")
        
        if changed_files:
            print(f"\n📋 Изменённые файлы:")
            for file_path in changed_files[:10]:
                print(f"   • {os.path.basename(file_path)}")
            
            if len(changed_files) > 10:
                print(f"   • ... и еще {len(changed_files) - 10} файлов")

def command_line_mode():
    """Режим командной строки"""
    if len(sys.argv) < 2:
        print("Использование:")
        print("  python script.py [номера файлов через пробел]")
        print()
        print("Примеры:")
        print("  python script.py 88 2310 350")
        print("  python script.py 100 200 300")
        print()
        return
    
    file_numbers = sys.argv[1:]
    
    print(f"🔍 Поиск файлов с номерами: {', '.join(file_numbers)}...")
    
    found_files = find_files_by_number(file_numbers)
    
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
            print(f"✓ [{i}/{len(found_files)}] {os.path.basename(file_path)}: изменён")
    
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