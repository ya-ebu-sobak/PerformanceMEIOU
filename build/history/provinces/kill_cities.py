import re
import os
import sys

def find_files_by_culture(culture_name):
    """Находит файлы, содержащие строку culture = [culture_name]"""
    found_files = []
    
    # Формируем паттерн для поиска культуры
    culture_patterns = [
        re.compile(rf'^\s*culture\s*=\s*{re.escape(culture_name)}\s*$', re.IGNORECASE),
        re.compile(rf'^\s*culture\s*=\s*"{re.escape(culture_name)}"\s*$', re.IGNORECASE),
        re.compile(rf'^\s*culture\s*:\s*{re.escape(culture_name)}\s*$', re.IGNORECASE),
    ]
    
    # Расширения файлов для поиска
    extensions = ['.txt', '.yml', '.yaml', '.json', '.ini', '.cfg', '.conf', '.py']
    
    # Ищем во всех файлах
    for root, dirs, files in os.walk('.'):
        for file in files:
            # Проверяем расширение файла
            if any(file.lower().endswith(ext) for ext in extensions):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    # Ищем строку с культурой
                    lines = content.split('\n')
                    found = False
                    for line in lines:
                        for pattern in culture_patterns:
                            if pattern.match(line.strip()):
                                found = True
                                break
                        if found:
                            break
                    
                    if found:
                        found_files.append(file_path)
                
                except Exception:
                    continue
    
    return found_files

def process_content(content):
    """
    Обрабатывает содержимое файла:
    1. Удаляет указанные блоки и флаги
    2. Заменяет base_production на 0
    3. Заменяет value в set_key для starting_urban_pop_1350 на 0.000
    """
    lines = content.split('\n')
    result_lines = []
    i = 0
    n = len(lines)
    
    # Список модификаторов для удаления
    modifiers_to_remove = [
        'urban_goods_cloth',
        'urban_goods_metalwork', 
        'urban_goods_naval_supplies',
        'urban_goods_luxury_cloth'
    ]
    
    # Флаги для удаления
    flags_to_remove = [
        'TN_Major',
        'TN_Important', 
        'TN_Minor'
    ]
    
    while i < n:
        line = lines[i].rstrip('\r\n')
        original_line = line
        
        # 1. Удаление блоков add_permanent_province_modifier
        if 'add_permanent_province_modifier' in line and '{' in line:
            block_start = i
            brace_count = 1
            should_remove = False
            
            j = i + 1
            while j < n and brace_count > 0:
                current_line = lines[j].rstrip('\r\n')
                brace_count += current_line.count('{')
                brace_count -= current_line.count('}')
                
                for modifier in modifiers_to_remove:
                    if f'name = {modifier}' in current_line:
                        should_remove = True
                        break
                
                j += 1
            
            if should_remove:
                i = j
                continue
            else:
                for k in range(block_start, min(j, n)):
                    result_lines.append(lines[k].rstrip('\r\n'))
                i = j
                continue
        
        # 2. Удаление флагов set_province_flag
        flag_found = False
        for flag in flags_to_remove:
            if f'set_province_flag = {flag}' in line:
                flag_found = True
                break
        
        if flag_found:
            i += 1
            continue
        
        # 3. Замена base_production = (любая цифра) на base_production = 0
        if 'base_production' in line:
            # Используем регулярное выражение для поиска base_production = число
            line = re.sub(
                r'(base_production\s*=\s*)[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?',
                r'\g<1>0',
                line,
                flags=re.IGNORECASE
            )
        
        # 4. Замена value в set_key для starting_urban_pop_1350 на 0.000
        if 'set_key' in line and 'starting_urban_pop_1350' in line:
            # Проверяем однострочный блок
            if '{' in line and '}' in line:
                # Однострочный блок
                line = re.sub(
                    r'(set_key\s*=\s*\{[^}]*lhs\s*=\s*starting_urban_pop_1350[^}]*value\s*=\s*)[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?([^}]*\})',
                    r'\g<1>0.000\g<2>',
                    line,
                    flags=re.IGNORECASE
                )
            else:
                # Многострочный блок, нужно проверить следующие строки
                # Начнем собирать блок
                block_lines = [line]
                j = i + 1
                in_block = True
                
                while j < n and in_block:
                    block_line = lines[j].rstrip('\r\n')
                    block_lines.append(block_line)
                    
                    if '{' in line and '}' not in line:
                        # Если открывающая скобка была в первой строке, ищем закрывающую
                        if '}' in block_line:
                            in_block = False
                    elif '{' in block_line:
                        # Если открывающая скобка в текущей строке
                        if '}' in block_line:
                            in_block = False
                    
                    j += 1
                
                # Объединяем блок и обрабатываем
                block_text = '\n'.join(block_lines)
                processed_block = re.sub(
                    r'(set_key\s*=\s*\{[^}]*lhs\s*=\s*starting_urban_pop_1350[^}]*value\s*=\s*)[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?([^}]*\})',
                    r'\g<1>0.000\g<2>',
                    block_text,
                    flags=re.IGNORECASE
                )
                
                # Разделяем обратно на строки
                if processed_block != block_text:
                    processed_lines = processed_block.split('\n')
                    result_lines.extend(processed_lines)
                    i = j
                    continue
        
        # Если строка не была обработана выше, добавляем ее
        if line != original_line or not flag_found:
            result_lines.append(line)
        
        i += 1
    
    # Еще раз обработаем для случаев, которые могли быть пропущены
    content = '\n'.join(result_lines)
    
    # Глобальная замена base_production
    content = re.sub(
        r'(base_production\s*=\s*)[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?',
        r'\g<1>0',
        content,
        flags=re.IGNORECASE
    )
    
    # Глобальная замена value в set_key для starting_urban_pop_1350
    # Работает для однострочных и многострочных блоков
    def replace_set_key_value(match):
        block = match.group(0)
        # Находим и заменяем значение value
        block = re.sub(
            r'(value\s*=\s*)[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?',
            r'\g<1>0.000',
            block,
            flags=re.IGNORECASE
        )
        return block
    
    # Поиск блоков set_key с starting_urban_pop_1350
    content = re.sub(
        r'set_key\s*=\s*\{[^}]*lhs\s*=\s*starting_urban_pop_1350[^}]*\}',
        replace_set_key_value,
        content,
        flags=re.IGNORECASE | re.DOTALL
    )
    
    return content

def process_file(file_path):
    """Обрабатывает один файл"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        original_content = content
        
        # Обрабатываем содержимое
        new_content = process_content(content)
        
        # Если содержимое изменилось, сохраняем файл
        if new_content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True, file_path
        
        return False, file_path
    
    except Exception as e:
        print(f"✗ Ошибка при обработке {os.path.basename(file_path)}: {e}")
        return False, file_path

def main_loop():
    """Основной цикл работы скрипта"""
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("=" * 80)
    print("=== УДАЛЕНИЕ БЛОКОВ, ФЛАГОВ И ЗАМЕНА ЗНАЧЕНИЙ ПО КУЛЬТУРЕ ===")
    print("=" * 80)
    
    print("\n📋 ФОРМАТ ВВОДА:")
    print("  [НАЗВАНИЕ КУЛЬТУРЫ]")
    print()
    print("📝 ПРИМЕРЫ:")
    print("  english        - найдет файлы с culture = english")
    print("  french         - найдет файлы с culture = french")
    print("  german         - найдет файлы с culture = german")
    print()
    print("🔧 ВЫПОЛНЯЕМЫЕ ДЕЙСТВИЯ В НАЙДЕННЫХ ФАЙЛАХ:")
    print()
    print("  1. Удаление блоков add_permanent_province_modifier:")
    print("     • urban_goods_cloth")
    print("     • urban_goods_metalwork")
    print("     • urban_goods_naval_supplies")
    print("     • urban_goods_luxury_cloth")
    print()
    print("  2. Удаление флагов set_province_flag:")
    print("     • TN_Major")
    print("     • TN_Important")
    print("     • TN_Minor")
    print()
    print("  3. Замена base_production:")
    print("     • base_production = (любое число) → base_production = 0")
    print()
    print("  4. Замена значения в set_key для starting_urban_pop_1350:")
    print("     • set_key = { lhs = starting_urban_pop_1350 value = X }")
    print("     • X (любое число) → 0.000")
    print()
    print("🔍 ПОИСК ФАЙЛОВ:")
    print("  • Ищет строку culture = [введенная_культура]")
    print("  • Ищет файлы в текущей папке и всех подпапках")
    print("  • Поддерживает различные форматы файлов")
    print()
    print("🚪 ДЛЯ ВЫХОДА введите: exit, quit или 0")
    print("=" * 80)
    
    while True:
        print("\n" + "-" * 80)
        
        # Запрос ввода культуры
        user_input = input("Введите название культуры (например: english): ").strip()
        
        # Проверка на выход
        if user_input.lower() in ['exit', 'quit', 'выход', '0']:
            print("\n👋 Выход из программы...")
            break
        
        if not user_input:
            print("❌ Ошибка: не введено название культуры")
            continue
        
        culture_name = user_input
        
        print(f"\n🔍 Поиск файлов с culture = {culture_name}...")
        
        # Находим файлы по культуре
        found_files = find_files_by_culture(culture_name)
        
        if not found_files:
            print(f"❌ Файлы с culture = {culture_name} не найдены")
            continue
        
        print(f"✅ Найдено файлов: {len(found_files)}")
        print("🔄 Начинаю обработку...")
        
        # Обрабатываем найденные файлы
        changed_files = []
        
        for i, file_path in enumerate(found_files, 1):
            changed, file_path = process_file(file_path)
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
            for file_path in changed_files[:10]:  # Показываем первые 10
                print(f"   • {os.path.basename(file_path)}")
            
            if len(changed_files) > 10:
                print(f"   • ... и еще {len(changed_files) - 10} файлов")

def command_line_mode():
    """Режим командной строки"""
    if len(sys.argv) < 2:
        print("Использование:")
        print("  python script.py [название культуры]")
        print()
        print("Примеры:")
        print("  python script.py english")
        print("  python script.py french")
        print("  python script.py german")
        print()
        return
    
    culture_name = sys.argv[1]
    
    print(f"🔍 Поиск файлов с culture = {culture_name}...")
    
    found_files = find_files_by_culture(culture_name)
    
    if not found_files:
        print(f"❌ Файлы с culture = {culture_name} не найдены")
        return
    
    print(f"✅ Найдено файлов: {len(found_files)}")
    print("🔄 Начинаю обработку...")
    
    changed_files = []
    
    for i, file_path in enumerate(found_files, 1):
        changed, file_path = process_file(file_path)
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