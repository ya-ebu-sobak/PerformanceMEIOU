import re
import os
import sys

def find_files_with_flags():
    """Находит все файлы в папке, содержащие указанные флаги"""
    found_files = []
    current_script = os.path.abspath(__file__)
    
    # Расширения файлов для поиска (исключаем .py файлы)
    extensions = ['.txt', '.yml', '.yaml', '.json', '.ini', '.cfg', '.conf']
    
    # Флаги для удаления
    flags_to_remove = [
        'set_province_flag = fruits',
        'set_province_flag = wine',
        'set_province_flag = sugar',
        'set_province_flag = olive',
        'set_province_flag = dates'
    ]
    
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
                    
                    # Ищем любой из указанных флагов
                    has_flag = False
                    for flag in flags_to_remove:
                        if flag in content:
                            has_flag = True
                            break
                    
                    if has_flag:
                        found_files.append(file_path)
                
                except Exception as e:
                    print(f"⚠️  Не удалось прочитать файл {file}: {e}")
                    continue
    
    return found_files

def remove_flags(content):
    """
    Удаляет указанные флаги из содержимого файла
    """
    lines = content.split('\n')
    result_lines = []
    
    # Флаги для удаления
    flags_to_remove = [
        'set_province_flag = fruits',
        'set_province_flag = wine',
        'set_province_flag = sugar',
        'set_province_flag = olive',
        'set_province_flag = dates'
    ]
    
    for line in lines:
        line_stripped = line.rstrip()
        
        # Проверяем, является ли строка одним из флагов для удаления
        is_flag_to_remove = False
        for flag in flags_to_remove:
            # Проверяем точное совпадение (учитываем возможные пробелы в начале)
            if flag in line_stripped and line_stripped.lstrip().startswith(flag):
                is_flag_to_remove = True
                break
        
        # Если это не флаг для удаления, добавляем строку в результат
        if not is_flag_to_remove:
            result_lines.append(line)
    
    return '\n'.join(result_lines)

def process_file(file_path):
    """Обрабатывает один файл: удаляет указанные флаги"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        # Подсчитываем количество каждого флага до удаления
        flags_before = {
            'fruits': content.count('set_province_flag = fruits'),
            'wine': content.count('set_province_flag = wine'),
            'sugar': content.count('set_province_flag = sugar'),
            'olive': content.count('set_province_flag = olive'),
            'dates': content.count('set_province_flag = dates')
        }
        
        # Если ни одного флага нет, возвращаем False
        total_flags_before = sum(flags_before.values())
        if total_flags_before == 0:
            return False, flags_before, file_path
        
        original_content = content
        
        # Удаляем флаги
        new_content = remove_flags(content)
        
        # Если содержимое изменилось, сохраняем файл
        if new_content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            # Подсчитываем количество каждого флага после удаления
            flags_after = {
                'fruits': new_content.count('set_province_flag = fruits'),
                'wine': new_content.count('set_province_flag = wine'),
                'sugar': new_content.count('set_province_flag = sugar'),
                'olive': new_content.count('set_province_flag = olive'),
                'dates': new_content.count('set_province_flag = dates')
            }
            
            # Вычисляем сколько флагов удалено
            flags_removed = {}
            for flag_name in flags_before:
                flags_removed[flag_name] = flags_before[flag_name] - flags_after[flag_name]
            
            return True, flags_removed, file_path
        
        return False, flags_before, file_path
    
    except Exception as e:
        print(f"✗ Ошибка при обработке {os.path.basename(file_path)}: {e}")
        return False, {}, file_path

def main_loop():
    """Основной цикл работы скрипта"""
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("=" * 80)
    print("=== УДАЛЕНИЕ ФЛАГОВ FRUITS, WINE, SUGAR, OLIVE, DATES ===")
    print("=" * 80)
    
    print("\n🔧 КАКИЕ ФЛАГИ БУДУТ УДАЛЕНЫ:")
    print("  • set_province_flag = fruits")
    print("  • set_province_flag = wine")
    print("  • set_province_flag = sugar")
    print("  • set_province_flag = olive")
    print("  • set_province_flag = dates")
    print()
    print("⚠️  ВАЖНО:")
    print("  • Удаляются ТОЛЬКО указанные флаги")
    print("  • Все остальные флаги и содержимое остаются без изменений")
    print("  • Ищет ВСЕ файлы в текущей папке и подпапках")
    print("  • Не обрабатывает Python файлы (.py) и сам скрипт")
    print()
    print("🔍 ПОИСК ФАЙЛОВ:")
    print("  • Ищет файлы с расширениями: .txt, .yml, .yaml, .json, .ini, .cfg, .conf")
    print("  • Ищет во всех подпапках")
    print()
    print("🚪 ДЛЯ ВЫХОДА введите: exit, quit или 0")
    print("=" * 80)
    
    while True:
        print("\n" + "-" * 80)
        
        # Запрос подтверждения
        user_input = input("Найти и удалить указанные флаги во всех файлах? (да/нет): ").strip().lower()
        
        # Проверка на выход
        if user_input in ['exit', 'quit', 'выход', '0']:
            print("\n👋 Выход из программы...")
            break
        
        if user_input not in ['да', 'yes', 'y', 'д']:
            print("❌ Отменено.")
            continue
        
        print("\n🔍 Поиск файлов с указанными флагами...")
        
        # Находим файлы с флагами
        found_files = find_files_with_flags()
        
        if not found_files:
            print("✅ Файлы с указанными флагами не найдены.")
            continue
        
        print(f"✅ Найдено файлов: {len(found_files)}")
        print("🔄 Начинаю обработку...")
        
        # Обрабатываем найденные файлы
        changed_files = []
        total_flags_removed = {
            'fruits': 0,
            'wine': 0,
            'sugar': 0,
            'olive': 0,
            'dates': 0
        }
        
        for i, file_path in enumerate(found_files, 1):
            changed, flags_removed, file_path = process_file(file_path)
            if changed:
                changed_files.append(file_path)
                
                # Собираем информацию об удаленных флагах
                removed_info = []
                for flag_name, count in flags_removed.items():
                    if count > 0:
                        removed_info.append(f"{flag_name}: {count}")
                        total_flags_removed[flag_name] += count
                
                if removed_info:
                    print(f"✓ [{i}/{len(found_files)}] {os.path.basename(file_path)}: удалено {', '.join(removed_info)}")
            else:
                print(f"○ [{i}/{len(found_files)}] {os.path.basename(file_path)}: без изменений")
        
        # Результаты
        print(f"\n✅ ОБРАБОТКА ЗАВЕРШЕНА!")
        print(f"   📊 Всего найдено файлов: {len(found_files)}")
        print(f"   📝 Изменено файлов: {len(changed_files)}")
        
        # Выводим статистику по удаленным флагам
        print(f"   🗑️  Всего удалено флагов:")
        total_all_flags = 0
        for flag_name, count in total_flags_removed.items():
            if count > 0:
                print(f"     • {flag_name}: {count}")
                total_all_flags += count
        
        if total_all_flags == 0:
            print("     • (ни одного флага не удалено)")
        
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
                report_file = "flags_removal_report.txt"
                with open(report_file, 'w', encoding='utf-8') as f:
                    f.write("Отчет об удалении флагов\n")
                    f.write("=" * 60 + "\n")
                    f.write("Удаляемые флаги:\n")
                    f.write("  - set_province_flag = fruits\n")
                    f.write("  - set_province_flag = wine\n")
                    f.write("  - set_province_flag = sugar\n")
                    f.write("  - set_province_flag = olive\n")
                    f.write("  - set_province_flag = dates\n\n")
                    f.write(f"Всего найдено файлов: {len(found_files)}\n")
                    f.write(f"Изменено файлов: {len(changed_files)}\n\n")
                    
                    if any(count > 0 for count in total_flags_removed.values()):
                        f.write("Удалено флагов:\n")
                        for flag_name, count in total_flags_removed.items():
                            if count > 0:
                                f.write(f"  - {flag_name}: {count}\n")
                    
                    if changed_files:
                        f.write("\nИзменённые файлы:\n")
                        for file_path in changed_files:
                            f.write(f"  - {file_path}\n")
                
                print(f"✅ Отчет сохранен в файл: {report_file}")
            except Exception as e:
                print(f"❌ Не удалось сохранить отчет: {e}")

def command_line_mode():
    """Режим командной строки - автоматическая обработка"""
    print("🔍 Поиск файлов с указанными флагами...")
    
    found_files = find_files_with_flags()
    
    if not found_files:
        print("✅ Файлы с указанными флагами не найдены.")
        return
    
    print(f"✅ Найдено файлов: {len(found_files)}")
    print("🔄 Начинаю обработку...")
    
    changed_files = []
    total_flags_removed = {
        'fruits': 0,
        'wine': 0,
        'sugar': 0,
        'olive': 0,
        'dates': 0
    }
    
    for i, file_path in enumerate(found_files, 1):
        changed, flags_removed, file_path = process_file(file_path)
        if changed:
            changed_files.append(file_path)
            for flag_name, count in flags_removed.items():
                if count > 0:
                    total_flags_removed[flag_name] += count
            print(f"✓ [{i}/{len(found_files)}] {os.path.basename(file_path)}: обработан")
    
    print(f"\n✅ Готово!")
    print(f"   📊 Всего найдено файлов: {len(found_files)}")
    print(f"   📝 Изменено файлов: {len(changed_files)}")
    
    # Выводим статистику
    total_all_flags = sum(total_flags_removed.values())
    if total_all_flags > 0:
        print(f"   🗑️  Удалено флагов: {total_all_flags}")
        for flag_name, count in total_flags_removed.items():
            if count > 0:
                print(f"     • {flag_name}: {count}")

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