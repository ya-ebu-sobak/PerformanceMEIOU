import os
import re
import sys
import subprocess

def install_and_import(package):
    """Автоматическая установка пакета, если он не установлен"""
    try:
        __import__(package)
    except ImportError:
        print(f"📦 Устанавливаю {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ {package} успешно установлен")
    finally:
        globals()[package] = __import__(package)

# Устанавливаем и импортируем chardet
install_and_import('chardet')

def detect_encoding(filepath):
    """
    Определяет кодировку файла
    """
    with open(filepath, 'rb') as file:
        raw_data = file.read(10000)  # Читаем первые 10000 байт для определения кодировки
        result = chardet.detect(raw_data)
        encoding = result['encoding'] or 'utf-8'
        
        # Для безопасности, если chardet не уверен
        confidence = result.get('confidence', 0)
        if confidence < 0.7:
            # Попробуем другие распространенные кодировки
            common_encodings = ['utf-8', 'cp1252', 'latin-1', 'iso-8859-1', 'cp1251', 'windows-1252']
            for enc in common_encodings:
                try:
                    raw_data.decode(enc)
                    encoding = enc
                    break
                except:
                    continue
        
        return encoding

def remove_monarch_blocks(content_lines):
    """
    Удаляет все блоки, содержащие монархов
    """
    result_lines = []
    in_monarch_block = False
    block_depth = 0
    monarch_start_depth = 0
    
    for line in content_lines:
        # Если находим начало блока с монархом
        if 'monarch' in line.lower() and '=' in line and '{' in line:
            in_monarch_block = True
            monarch_start_depth = block_depth
            # Увеличиваем глубину для открывающей скобки в этой же строке
            block_depth += line.count('{')
            continue
        
        # Если мы внутри блока монарха
        if in_monarch_block:
            # Считаем скобки для отслеживания вложенности
            open_braces = line.count('{')
            close_braces = line.count('}')
            block_depth += open_braces - close_braces
            
            # Если вернулись на уровень, где начался блок монарха
            if block_depth <= monarch_start_depth and close_braces > 0:
                in_monarch_block = False
                monarch_start_depth = 0
            continue
        
        # Добавляем строки, которые не в блоке монарха
        result_lines.append(line)
    
    return result_lines

def process_files(tags):
    """
    Обрабатывает файлы по введенным тегам
    """
    # Определяем текущую директорию скрипта
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Список файлов в текущей директории
    files = os.listdir(script_dir)
    
    # Список новых строк для добавления (в начало файла)
    new_lines = [
        "government = tribal",
        "add_government_reform = Pol_Identity1",
        "add_government_reform = Pol_Leadership2",
        "add_government_reform = Pol_Tradition4",
        "add_government_reform = Pol_Nobility1",
        "add_government_reform = Pol_Centralisation1"
    ]
    
    # Регулярные выражения для поиска старых строк
    gov_pattern = re.compile(r'^\s*government\s*=\s*.+', re.IGNORECASE)
    reform_pattern = re.compile(r'^\s*add_government_reform\s*=\s*.+', re.IGNORECASE)
    
    # Обрабатываем каждый тег
    for tag in tags:
        tag = tag.strip().upper()  # Приводим к верхнему регистру и убираем пробелы
        
        # Ищем файлы, начинающиеся с тега
        matching_files = [f for f in files if f.upper().startswith(tag + " - ")]
        
        if not matching_files:
            print(f"⚠️  Файл для тега {tag} не найден")
            continue
        
        # Обрабатываем каждый найденный файл
        for filename in matching_files:
            filepath = os.path.join(script_dir, filename)
            
            try:
                # Определяем кодировку файла
                encoding = detect_encoding(filepath)
                print(f"📄 Файл {filename} использует кодировку: {encoding}")
                
                # Читаем содержимое файла с определенной кодировкой
                with open(filepath, 'r', encoding=encoding, errors='replace') as file:
                    lines = file.readlines()
                
                # Удаляем блоки с монархами
                lines = remove_monarch_blocks(lines)
                
                # Фильтруем старые строки
                filtered_lines = []
                for line in lines:
                    # Пропускаем строки, которые нужно заменить
                    if gov_pattern.match(line) or reform_pattern.match(line):
                        continue
                    filtered_lines.append(line)
                
                # Добавляем новые строки в НАЧАЛО файла
                new_lines_with_newline = [line + "\n" for line in new_lines]
                result_lines = new_lines_with_newline + filtered_lines
                
                # Записываем обратно в файл с той же кодировкой
                with open(filepath, 'w', encoding=encoding) as file:
                    file.writelines(result_lines)
                
                print(f"✅ Файл {filename} успешно обновлен")
                print(f"   - Добавлены новые строки в начало")
                print(f"   - Удалены старые government/reform строки")
                print(f"   - Удалены все блоки с монархами")
                
            except Exception as e:
                print(f"❌ Ошибка при обработке файла {filename}: {str(e)}")

def main():
    print("=" * 60)
    print("СКРИПТ ДЛЯ ОБНОВЛЕНИЯ ФАЙЛОВ И УДАЛЕНИЯ МОНАРХОВ")
    print("=" * 60)
    print("\nФункции скрипта:")
    print("1. Добавляет правительственные реформы в начало файла")
    print("2. Удаляет старые government/reform строки")
    print("3. Удаляет ВСЕ блоки с монархами (monarch)")
    print("\nВведите теги через пробел (например: FRA CMJ ENG):")
    
    # Получаем ввод от пользователя
    user_input = input("> ").strip()
    
    if not user_input:
        print("❌ Не введены теги")
        return
    
    # Разделяем теги по пробелам
    tags = user_input.split()
    
    # Запускаем обработку
    print(f"\n🔍 Обрабатываю теги: {', '.join(tags)}")
    print("-" * 40)
    process_files(tags)
    
    print("\n" + "=" * 60)
    print("🎯 ОБРАБОТКА ЗАВЕРШЕНА!")
    print("=" * 60)

if __name__ == "__main__":
    main()