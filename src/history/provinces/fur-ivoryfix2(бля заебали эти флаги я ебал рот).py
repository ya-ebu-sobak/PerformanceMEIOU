import re
import os
import sys

def find_files_with_modifiers():
    """Находит все файлы в папке, содержащие указанные модификаторы"""
    found_files = []
    current_script = os.path.abspath(__file__)
    
    # Расширения файлов для поиска (исключаем .py файлы)
    extensions = ['.txt', '.yml', '.yaml', '.json', '.ini', '.cfg', '.conf']
    
    # Паттерны для поиска модификаторов
    fur_pattern = re.compile(r'name\s*=\s*["\']?fur_medium["\']?', re.IGNORECASE)
    ivory_pattern = re.compile(r'name\s*=\s*["\']?ivory_medium["\']?', re.IGNORECASE)
    
    # Ищем во всех файлах в текущей папке и подпапках
    for root, dirs, files in os.walk('.'):
        # Пропускаем системные папки
        dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', 'venv', 'env']]
        
        for file in files:
            # Пропускаем файлы с расширением .py
            if file.endswith('.py'):
                continue
                
            # Проверяем другие расширения
            if any(file.lower().endswith(ext) for ext in extensions):
                file_path = os.path.abspath(os.path.join(root, file))
                
                # Пропускаем текущий скрипт
                if file_path == current_script:
                    continue
                    
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    # Ищем модификаторы fur_medium или ivory_medium
                    if (fur_pattern.search(content) or ivory_pattern.search(content)):
                        found_files.append(file_path)
                
                except Exception as e:
                    print(f"⚠️  Не удалось прочитать файл {file}: {e}")
                    continue
    
    return found_files

def process_file_content(content):
    """
    Обрабатывает содержимое файла:
    Добавляет set_province_flag = game после строки 450.1.1 = {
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
                    
                    # Если нашли флаг game с правильным отступом
                    if ('set_province_flag = game' in next_line and 
                        next_indent == indent + 4):
                        has_flag = True
                        break
                    
                    # Если нашли закрывающую скобку на том же уровне
                    if next_indent == indent and '}' in next_line:
                        break
                        
                    j += 1
                
                # Если флага game нет, добавляем его
                if not has_flag:
                    result_lines.append(' ' * (indent + 4) + 'set_province_flag = game')
                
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
                    
                    # Если нашли флаг game с правильным отступом
                    if ('set_province_flag = game' in next_line and 
                        next_indent == indent + 4):
                        has_flag = True
                        break
                    
                    # Если нашли закрывающую скобку на том же уровне
                    if next_indent == indent and '}' in next_line:
                        break
                        
                    j += 1
                
                # Если флага game нет, добавляем его
                if not has_flag:
                    result_lines.append(' ' * (indent + 4) + 'set_province_flag = game')
                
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
    print("=== ДОБАВЛЕНИЕ ФЛАГА GAME В ФАЙЛАХ С МОДИФИКАТОРАМИ ===")
    print("=" * 80)
    
    print("\n🔍 КАКИЕ ФАЙЛЫ БУДУТ ОБРАБОТАНЫ:")
    print("  • Файлы, содержащие модификаторы:")
    print('      name = "fur_medium"    или    name = "ivory_medium"')
    print("  • Внутри блоков:")
    print("      add_permanent_province_modifier = {")
    print('          name = "fur_medium" / "ivory_medium"')
    print("          duration = -1")
    print("      }")
    print()
    print("🔧 ВЫПОЛНЯЕМЫЕ ДЕЙСТВИЯ В НАЙДЕННЫХ ФАЙЛАХ:")
    print("  • После строки '450.1.1 = {' добавляет 'set_province_flag = game'")
    print("  • Если нет '450.1.1 = {', ищет '200.1.1 = {' и добавляет после неё")
    print("  • Сохраняет правильные отступы")
    print("  • Не добавляет дубликаты")
    print("  • Все остальные строки остаются без изменений")
    print()
    print("⚠️  ВАЖНО:")
    print("  • Ищет ВСЕ файлы в текущей папке и подпапках")
    print("  • Не обрабатывает Python файлы (.py) и сам скрипт")
    print("  • Если в файле нет строк 450.1.1 = { или 200.1.1 = {, изменения не вносятся")
    print()
    print("🚪 ДЛЯ ВЫХОДА введите: exit, quit или 0")
    print("=" * 80)
    
    while True:
        print("\n" + "-" * 80)
        
        # Запрос подтверждения
        user_input = input("Найти файлы с модификаторами и добавить флаг game? (да/нет): ").strip().lower()
        
        # Проверка на выход
        if user_input in ['exit', 'quit', 'выход', '0']:
            print("\n👋 Выход из программы...")
            break
        
        if user_input not in ['да', 'yes', 'y', 'д']:
            print("❌ Отменено.")
            continue
        
        print("\n🔍 Поиск файлов с модификаторами fur_medium и ivory_medium...")
        
        # Находим файлы с модификаторами
        found_files = find_files_with_modifiers()
        
        if not found_files:
            print("✅ Файлы с указанными модификаторами не найдены.")
            continue
        
        print(f"✅ Найдено файлов: {len(found_files)}")
        print("🔄 Начинаю обработку...")
        
        # Обрабатываем найденные файлы
        changed_files = []
        
        for i, file_path in enumerate(found_files, 1):
            changed = process_file(file_path)
            if changed:
                changed_files.append(file_path)
                print(f"✓ [{i}/{len(found_files)}] {os.path.basename(file_path)}: добавлен флаг game")
            else:
                print(f"○ [{i}/{len(found_files)}] {os.path.basename(file_path)}: без изменений (флаг уже есть или нет строк 450.1.1/200.1.1)")
        
        # Результаты
        print(f"\n✅ ОБРАБОТКА ЗАВЕРШЕНА!")
        print(f"   📊 Всего найдено файлов: {len(found_files)}")
        print(f"   📝 Изменено файлов: {len(changed_files)}")
        
        if changed_files:
            print(f"\n📋 Изменённые файлы:")
            for file_path in changed_files[:20]:
                print(f"   • {os.path.basename(file_path)}")
            
            if len(changed_files) > 20:
                print(f"   • ... и еще {len(changed_files) - 20} файлов")
        
        # Сохраняем отчет в файл
        save_report = input("\nСохранить отчет в файл? (да/нет): ").strip().lower()
        if save_report in ['да', 'yes', 'y', 'д']:
            try:
                report_file = "game_flag_report.txt"
                with open(report_file, 'w', encoding='utf-8') as f:
                    f.write("Отчет о добавлении флага game\n")
                    f.write("=" * 60 + "\n")
                    f.write(f"Всего найдено файлов с модификаторами: {len(found_files)}\n")
                    f.write(f"Изменено файлов: {len(changed_files)}\n\n")
                    
                    if changed_files:
                        f.write("Файлы с добавленным флагом game:\n")
                        for file_path in changed_files:
                            f.write(f"  - {file_path}\n")
                    
                    if len(found_files) > len(changed_files):
                        f.write(f"\nФайлы без изменений (нет строк 450.1.1 или 200.1.1): {len(found_files) - len(changed_files)}\n")
                
                print(f"✅ Отчет сохранен в файл: {report_file}")
            except Exception as e:
                print(f"❌ Не удалось сохранить отчет: {e}")

def command_line_mode():
    """Режим командной строки - автоматическая обработка"""
    print("🔍 Поиск файлов с модификаторами fur_medium и ivory_medium...")
    
    found_files = find_files_with_modifiers()
    
    if not found_files:
        print("✅ Файлы с указанными модификаторами не найдены.")
        return
    
    print(f"✅ Найдено файлов: {len(found_files)}")
    print("🔄 Начинаю обработку...")
    
    changed_files = []
    
    for i, file_path in enumerate(found_files, 1):
        changed = process_file(file_path)
        if changed:
            changed_files.append(file_path)
            print(f"✓ [{i}/{len(found_files)}] {os.path.basename(file_path)}: добавлен флаг game")
    
    print(f"\n✅ Готово!")
    print(f"   📊 Всего найдено файлов: {len(found_files)}")
    print(f"   📝 Изменено файлов: {len(changed_files)}")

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