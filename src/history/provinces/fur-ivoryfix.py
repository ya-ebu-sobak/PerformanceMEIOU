import re
import os
import sys

def find_files_with_flags():
    """Находит все файлы в папке, содержащие указанные флаги (кроме Python файлов)"""
    found_files = []
    current_script = os.path.abspath(__file__)
    
    # Расширения файлов для поиска (исключаем .py файлы)
    extensions = ['.txt', '.yml', '.yaml', '.json', '.ini', '.cfg', '.conf']
    
    # Ищем во всех файлах в текущей папке и подпапках
    for root, dirs, files in os.walk('.'):
        # Пропускаем папку с текущим скриптом и другие системные папки
        dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', 'venv', 'env']]
        
        for file in files:
            # Пропускаем файлы с расширением .py
            if file.endswith('.py'):
                continue
                
            # Проверяем другие расширения
            if any(file.lower().endswith(ext) for ext in extensions):
                file_path = os.path.abspath(os.path.join(root, file))
                
                # Пропускаем текущий скрипт (на всякий случай)
                if file_path == current_script:
                    continue
                    
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    # Ищем флаги ivory_medium или fur_medium
                    if ('set_province_flag = ivory_medium' in content or 
                        'set_province_flag = fur_medium' in content):
                        found_files.append(file_path)
                
                except Exception as e:
                    print(f"⚠️  Не удалось прочитать файл {file}: {e}")
                    continue
    
    return found_files

def replace_flags_with_modifiers(content):
    """
    Заменяет флаги на соответствующие модификаторы:
    - set_province_flag = ivory_medium → add_permanent_province_modifier блок с "ivory_medium"
    - set_province_flag = fur_medium → add_permanent_province_modifier блок с "fur_medium"
    """
    lines = content.split('\n')
    result_lines = []
    
    i = 0
    while i < len(lines):
        line = lines[i]
        original_line = line
        
        # Определяем отступ текущей строки
        indent = len(line) - len(line.lstrip())
        
        # Проверяем, является ли строка флагом ivory_medium
        if 'set_province_flag = ivory_medium' in line:
            # Проверяем, что это именно set_province_flag = ivory_medium, а не что-то другое
            if re.search(r'set_province_flag\s*=\s*ivory_medium\b', line, re.IGNORECASE):
                # Создаем блок для ivory_medium
                block_lines = [
                    ' ' * indent + 'add_permanent_province_modifier = {',
                    ' ' * (indent + 4) + 'name = "ivory_medium"',
                    ' ' * (indent + 4) + 'duration = -1',
                    ' ' * indent + '}'
                ]
                result_lines.extend(block_lines)
                i += 1
                continue
        
        # Проверяем, является ли строка флагом fur_medium
        elif 'set_province_flag = fur_medium' in line:
            # Проверяем, что это именно set_province_flag = fur_medium, а не что-то другое
            if re.search(r'set_province_flag\s*=\s*fur_medium\b', line, re.IGNORECASE):
                # Создаем блок для fur_medium
                block_lines = [
                    ' ' * indent + 'add_permanent_province_modifier = {',
                    ' ' * (indent + 4) + 'name = "fur_medium"',
                    ' ' * (indent + 4) + 'duration = -1',
                    ' ' * indent + '}'
                ]
                result_lines.extend(block_lines)
                i += 1
                continue
        
        # Если строка не является целевым флагом, оставляем её как есть
        result_lines.append(line)
        i += 1
    
    return '\n'.join(result_lines)

def process_file(file_path):
    """Обрабатывает один файл: заменяет флаги на модификаторы"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        # Подсчитываем количество замен
        ivory_count_before = len(re.findall(r'set_province_flag\s*=\s*ivory_medium\b', content, re.IGNORECASE))
        fur_count_before = len(re.findall(r'set_province_flag\s*=\s*fur_medium\b', content, re.IGNORECASE))
        
        if ivory_count_before == 0 and fur_count_before == 0:
            return False, 0, 0, file_path
        
        original_content = content
        
        # Заменяем флаги на модификаторы
        new_content = replace_flags_with_modifiers(content)
        
        # Если содержимое изменилось, сохраняем файл
        if new_content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            # Подсчитываем количество замен после обработки
            ivory_count_after = len(re.findall(r'set_province_flag\s*=\s*ivory_medium\b', new_content, re.IGNORECASE))
            fur_count_after = len(re.findall(r'set_province_flag\s*=\s*fur_medium\b', new_content, re.IGNORECASE))
            
            ivory_replaced = ivory_count_before - ivory_count_after
            fur_replaced = fur_count_before - fur_count_after
            
            return True, ivory_replaced, fur_replaced, file_path
        
        return False, 0, 0, file_path
    
    except Exception as e:
        print(f"✗ Ошибка при обработке {os.path.basename(file_path)}: {e}")
        return False, 0, 0, file_path

def main_loop():
    """Основной цикл работы скрипта"""
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("=" * 80)
    print("=== ЗАМЕНА ФЛАГОВ IVORY_MEDIUM И FUR_MEDIUM НА МОДИФИКАТОРЫ ===")
    print("=" * 80)
    
    print("\n🔧 ВЫПОЛНЯЕМЫЕ ДЕЙСТВИЯ:")
    print()
    print("  1. Замена set_province_flag = ivory_medium на:")
    print("     add_permanent_province_modifier = {")
    print('         name = "ivory_medium"')
    print("         duration = -1")
    print("     }")
    print()
    print("  2. Замена set_province_flag = fur_medium на:")
    print("     add_permanent_province_modifier = {")
    print('         name = "fur_medium"')
    print("         duration = -1")
    print("     }")
    print()
    print("⚠️  ВАЖНО:")
    print("  • Ищет ВСЕ файлы в текущей папке и подпапках")
    print("  • Заменяет ТОЛЬКО указанные флаги")
    print("  • Другие флаги и модификаторы остаются без изменений")
    print("  • Сохраняет правильные отступы")
    print("  • НЕ обрабатывает Python файлы (.py)")
    print()
    print("🔍 ПОИСК ФАЙЛОВ:")
    print("  • Ищет файлы с расширениями: .txt, .yml, .yaml, .json, .ini, .cfg, .conf")
    print("  • Игнорирует Python файлы (.py)")
    print("  • Ищет во всех подпапках")
    print()
    print("🚪 ДЛЯ ВЫХОДА введите: exit, quit или 0")
    print("=" * 80)
    
    while True:
        print("\n" + "-" * 80)
        
        # Запрос подтверждения
        user_input = input("Найти и заменить флаги во всех файлах? (да/нет): ").strip().lower()
        
        # Проверка на выход
        if user_input in ['exit', 'quit', 'выход', '0']:
            print("\n👋 Выход из программы...")
            break
        
        if user_input not in ['да', 'yes', 'y', 'д']:
            print("❌ Отменено.")
            continue
        
        print("\n🔍 Поиск файлов с флагами ivory_medium и fur_medium...")
        
        # Находим файлы с флагами
        found_files = find_files_with_flags()
        
        if not found_files:
            print("✅ Файлы с указанными флагами не найдены.")
            continue
        
        print(f"✅ Найдено файлов: {len(found_files)}")
        print("🔄 Начинаю обработку...")
        
        # Обрабатываем найденные файлы
        changed_files = []
        total_ivory_replaced = 0
        total_fur_replaced = 0
        
        for i, file_path in enumerate(found_files, 1):
            changed, ivory_replaced, fur_replaced, file_path = process_file(file_path)
            if changed:
                changed_files.append(file_path)
                
                actions = []
                if ivory_replaced > 0:
                    actions.append(f"ivory: {ivory_replaced}")
                if fur_replaced > 0:
                    actions.append(f"fur: {fur_replaced}")
                
                action_text = ", ".join(actions)
                print(f"✓ [{i}/{len(found_files)}] {os.path.basename(file_path)}: заменено {action_text}")
                
                total_ivory_replaced += ivory_replaced
                total_fur_replaced += fur_replaced
            else:
                print(f"○ [{i}/{len(found_files)}] {os.path.basename(file_path)}: без изменений")
        
        # Результаты
        print(f"\n✅ ОБРАБОТКА ЗАВЕРШЕНА!")
        print(f"   📊 Всего найдено файлов: {len(found_files)}")
        print(f"   📝 Изменено файлов: {len(changed_files)}")
        print(f"   🔄 Всего замен:")
        print(f"     • ivory_medium → модификатор: {total_ivory_replaced}")
        print(f"     • fur_medium → модификатор: {total_fur_replaced}")
        
        if changed_files:
            print(f"\n📋 Изменённые файлы:")
            for file_path in changed_files[:20]:  # Показываем первые 20
                print(f"   • {os.path.basename(file_path)}")
            
            if len(changed_files) > 20:
                print(f"   • ... и еще {len(changed_files) - 20} файлов")

def command_line_mode():
    """Режим командной строки - автоматическая обработка"""
    print("🔍 Поиск файлов с флагами ivory_medium и fur_medium...")
    
    found_files = find_files_with_flags()
    
    if not found_files:
        print("✅ Файлы с указанными флагами не найдены.")
        return
    
    print(f"✅ Найдено файлов: {len(found_files)}")
    print("🔄 Начинаю обработку...")
    
    changed_files = []
    total_ivory_replaced = 0
    total_fur_replaced = 0
    
    for i, file_path in enumerate(found_files, 1):
        changed, ivory_replaced, fur_replaced, file_path = process_file(file_path)
        if changed:
            changed_files.append(file_path)
            total_ivory_replaced += ivory_replaced
            total_fur_replaced += fur_replaced
            print(f"✓ [{i}/{len(found_files)}] {os.path.basename(file_path)}: обработан")
    
    print(f"\n✅ Готово!")
    print(f"   📊 Всего найдено файлов: {len(found_files)}")
    print(f"   📝 Изменено файлов: {len(changed_files)}")
    print(f"   🔄 Всего замен: ivory={total_ivory_replaced}, fur={total_fur_replaced}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--auto":
        command_line_mode()
    else:
        try:
            main_loop()
        except KeyboardInterrupt:
            print("\n\n👋 Прервано пользователем. Выход...")
        except Exception as e:
            print(f"\n❌ Непредвиденная ошибка: {e}")
            input("Нажмите Enter для выхода...")