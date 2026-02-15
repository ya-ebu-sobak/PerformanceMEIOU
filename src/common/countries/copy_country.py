import os
import sys

def read_file_with_fallback(file_path):
    """Читает файл, пробуя разные кодировки"""
    encodings = ['utf-8', 'windows-1252', 'cp1251', 'latin-1', 'iso-8859-1']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read(), encoding
        except UnicodeDecodeError:
            continue
    
    # Если ни одна кодировка не подошла, читаем как latin-1 с игнорированием ошибок
    with open(file_path, 'r', encoding='latin-1', errors='ignore') as f:
        return f.read(), 'latin-1'

def extract_all_blocks(source_file):
    """Извлекает color и всё после monarch_names до конца файла"""
    content, encoding = read_file_with_fallback(source_file)
    lines = content.split('\n')
    
    extracted_data = {}
    
    # Ищем color
    for i, line in enumerate(lines):
        if line.strip().startswith('color = {'):
            # Собираем весь блок color
            color_lines = []
            brace_count = 0
            
            for j in range(i, len(lines)):
                color_lines.append(lines[j])
                brace_count += lines[j].count('{')
                brace_count -= lines[j].count('}')
                
                if brace_count == 0:
                    extracted_data['color'] = '\n'.join(color_lines)
                    break
            break
    
    # Ищем monarch_names и всё после него
    for i, line in enumerate(lines):
        if 'monarch_names = {' in line.strip():
            # Берём всё от этой строки до конца файла
            extracted_data['post_monarch'] = '\n'.join(lines[i:])
            break
    
    return extracted_data, encoding

def replace_in_target(target_file, extracted_data):
    """Заменяет данные в целевом файле"""
    content, target_encoding = read_file_with_fallback(target_file)
    lines = content.split('\n')
    
    new_lines = []
    i = 0
    
    while i < len(lines):
        line = lines[i]
        
        # Заменяем color
        if line.strip().startswith('color = {') and 'color' in extracted_data:
            # Пропускаем старый color блок
            brace_count = 0
            for j in range(i, len(lines)):
                brace_count += lines[j].count('{')
                brace_count -= lines[j].count('}')
                if brace_count == 0:
                    i = j + 1
                    break
            
            # Добавляем новый color
            new_lines.append(extracted_data['color'])
            continue
        
        # Заменяем всё после monarch_names
        if 'monarch_names = {' in line.strip() and 'post_monarch' in extracted_data:
            # Добавляем новые блоки
            new_lines.append(extracted_data['post_monarch'])
            # Пропускаем до конца файла в исходном
            break
        
        new_lines.append(line)
        i += 1
    
    # Если monarch_names не найден, добавляем в конец
    if 'post_monarch' in extracted_data and 'monarch_names = {' not in content:
        new_lines.append(extracted_data['post_monarch'])
    
    # Сохраняем
    with open(target_file, 'w', encoding=target_encoding, errors='ignore') as f:
        f.write('\n'.join(new_lines))

def main():
    if len(sys.argv) != 3:
        print("Использование: python script.py <исходный_файл> <целевой_файл>")
        print("Пример: python script.py Cadurci Foix")
        sys.exit(1)
    
    source_name = sys.argv[1]
    target_name = sys.argv[2]
    
    # Добавляем расширение .txt если его нет
    if not source_name.endswith('.txt'):
        source_name += '.txt'
    if not target_name.endswith('.txt'):
        target_name += '.txt'
    
    # Определяем пути
    source_dir = r"D:\Documents\Paradox Interactive\Europa Universalis IV\mod\IR\common\countries"
    target_dir = r"D:\Documents\Paradox Interactive\Europa Universalis IV\mod\MEIOUandTaxes1\src\common\countries"
    
    source_path = os.path.join(source_dir, source_name)
    target_path = os.path.join(target_dir, target_name)
    
    # Проверяем существование файлов
    if not os.path.exists(source_path):
        print(f"Ошибка: исходный файл не найден: {source_path}")
        sys.exit(1)
    
    if not os.path.exists(target_path):
        print(f"Ошибка: целевой файл не найден: {target_path}")
        sys.exit(1)
    
    print(f"Извлечение данных из {source_name}...")
    extracted_data, encoding = extract_all_blocks(source_path)
    
    print(f"Замена данных в {target_name}...")
    replace_in_target(target_path, extracted_data)
    
    print("Готово!")

if __name__ == "__main__":
    main()