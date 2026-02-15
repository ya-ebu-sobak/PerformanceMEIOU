import re
import os
import sys

def find_exact_files(search_terms):
    """Находит файлы с точным совпадением поисковых терминов"""
    found_files = []
    
    for term in search_terms:
        for root, dirs, files in os.walk('.'):
            for file in files:
                name_without_ext = os.path.splitext(file)[0]
                parts = re.split(r'[\s\-_\.]+', name_without_ext)
                
                if term in parts:
                    full_path = os.path.join(root, file)
                    if full_path not in found_files:
                        found_files.append(full_path)
    
    return found_files

def replace_in_files(file_paths, replace_value):
    """Заменяет строки в файлах"""
    patterns = [
        (re.compile(r'(owner\s*=\s*)[A-Z]{3}\b', re.IGNORECASE), r'\1' + replace_value),
        (re.compile(r'(controller\s*=\s*)[A-Z]{3}\b', re.IGNORECASE), r'\1' + replace_value),
        (re.compile(r'(add_core\s*=\s*)[A-Z]{3}\b', re.IGNORECASE), r'\1' + replace_value)
    ]
    
    changed_count = 0
    replacements_count = 0
    
    for file_path in file_paths:
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            file_changes = 0
            for pattern, replacement in patterns:
                content, count = pattern.subn(replacement, content)
                file_changes += count
            
            if file_changes > 0:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                changed_count += 1
                replacements_count += file_changes
                print(f"✓ {os.path.basename(file_path)}: {file_changes} замен")
        
        except Exception as e:
            print(f"✗ {os.path.basename(file_path)}: ошибка")
    
    return changed_count, replacements_count

def parse_input_new_format(user_input):
    """
    Разбирает ввод пользователя на значение замены и номера файлов
    Формат: [3 буквы] [номера файлов]
    Возвращает: (значение_замены, список_номеров)
    """
    if not user_input:
        return "HAF", []
    
    parts = user_input.strip().split()
    
    # Проверяем первое слово - должно быть 3 заглавные буквы
    if len(parts) > 0 and re.match(r'^[A-Z]{3}$', parts[0].upper()):
        replace_value = parts[0].upper()
        numbers = parts[1:]
    else:
        # Если первое слово не 3 буквы, используем HAF по умолчанию
        # и все слова считаем номерами файлов
        replace_value = "HAF"
        numbers = parts
    
    return replace_value, numbers

def main_loop():
    """Основной цикл работы скрипта"""
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("=" * 60)
    print("=== ЗАМЕНА СТРОК В ФАЙЛАХ (НОВЫЙ ФОРМАТ) ===")
    print("=" * 60)
    
    print("\n📋 ФОРМАТ ВВОДА:")
    print("  [3 БУКВЫ] [НОМЕРА ФАЙЛОВ]")
    print()
    print("📝 ПРИМЕРЫ:")
    print("  ROM 350 338 337              → заменит на ROM")
    print("  MAM 2865 2866                → заменит на MAM")
    print("  HAF 350                      → заменит 350 на HAF")
    print("  350 338                      → заменит на HAF (по умолчанию)")
    print()
    print("🔍 ПОИСК ФАЙЛОВ:")
    print("  • 350 найдет '350.txt', но не '3500.txt'")
    print("  • Ищет файлы в текущей папке и всех подпапках")
    print()
    print("✏️  ЗАМЕНЯЕМЫЕ СТРОКИ:")
    print("  owner = XXX      → owner = [значение]")
    print("  controller = XXX → controller = [значение]")
    print("  add_core = XXX   → add_core = [значение]")
    print("  (где XXX - ровно 3 заглавные латинские буквы)")
    print()
    print("🚪 ДЛЯ ВЫХОДА введите: exit, quit или 0")
    print("=" * 60)
    
    while True:
        print("\n" + "-" * 60)
        
        # Запрос ввода
        user_input = input("Введите значение и номера файлов (например: ROM 350 338): ").strip()
        
        # Проверка на выход
        if user_input.lower() in ['exit', 'quit', 'выход', '0']:
            print("\n👋 Выход из программы...")
            break
        
        if not user_input:
            print("❌ Ошибка: не введены данные")
            continue
        
        # Разбираем ввод
        replace_value, numbers = parse_input_new_format(user_input)
        
        if not numbers:
            print("❌ Ошибка: не указаны номера файлов")
            continue
        
        # Находим файлы
        found_files = find_exact_files(numbers)
        
        if not found_files:
            print(f"❌ Файлы не найдены для номеров: {numbers}")
            continue
        
        # Выводим информацию
        print(f"\n🔍 Найдено файлов: {len(found_files)}")
        print(f"✏️  Замена на: '{replace_value}'")
        
        # Выполняем замену
        changed_count, replacements_count = replace_in_files(found_files, replace_value)
        
        # Результаты
        print(f"\n✅ Готово!")
        print(f"   📊 Обработано файлов: {len(found_files)}")
        print(f"   📝 Изменено файлов: {changed_count}")
        print(f"   🔄 Всего замен: {replacements_count}")

def command_line_mode():
    """Режим командной строки"""
    if len(sys.argv) < 2:
        print("Использование:")
        print("  python replace.py [3 буквы] [номера через пробел]")
        print()
        print("Примеры:")
        print("  python replace.py ROM 350 338 337")
        print("  python replace.py MAM 2865 2866")
        print("  python replace.py 350 338          (использует HAF)")
        print()
        return
    
    user_input = " ".join(sys.argv[1:])
    replace_value, numbers = parse_input_new_format(user_input)
    
    if not numbers:
        print("❌ Ошибка: не указаны номера файлов")
        return
    
    print(f"🔍 Поиск файлов: {numbers}")
    print(f"✏️  Замена на: '{replace_value}'")
    
    found_files = find_exact_files(numbers)
    
    if not found_files:
        print(f"❌ Файлы не найдены")
        return
    
    print(f"📁 Найдено файлов: {len(found_files)}")
    
    changed_count, replacements_count = replace_in_files(found_files, replace_value)
    
    print(f"\n✅ Готово!")
    print(f"   📊 Обработано файлов: {len(found_files)}")
    print(f"   📝 Изменено файлов: {changed_count}")
    print(f"   🔄 Всего замен: {replacements_count}")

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