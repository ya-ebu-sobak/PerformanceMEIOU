import os
import re
import glob
import shutil

def get_block(text, keyword, start_pos=0):
    """Находит блок key = { ... } с учетом вложенности скобок."""
    pattern = re.compile(r'\b' + keyword + r'\s*=\s*\{')
    match = pattern.search(text, start_pos)
    if not match:
        return None

    start = match.start()
    brace_start = match.end() - 1
    depth = 1
    i = brace_start + 1
    
    while i < len(text) and depth > 0:
        if text[i] == '{':
            depth += 1
        elif text[i] == '}':
            depth -= 1
        i += 1

    return {
        'start': start,
        'end': i,
        'inner_start': brace_start + 1,
        'inner_end': i - 1,
        'text': text[start:i]
    }

def is_zero_modifier(mod_text):
    """Проверяет наличие factor = 0 на верхнем уровне, игнорируя комментарии."""
    depth = 0
    i = 0
    while i < len(mod_text):
        if mod_text[i] == '#':  # Пропускаем комментарии
            while i < len(mod_text) and mod_text[i] != '\n':
                i += 1
        elif mod_text[i] == '{':
            depth += 1
            i += 1
        elif mod_text[i] == '}':
            depth -= 1
            i += 1
        elif depth == 1:
            match = re.match(r'factor\s*=\s*0(?:\.0*)?\b', mod_text[i:])
            if match:
                return True
            i += 1
        else:
            i += 1
    return False

def find_top_level_modifiers(inner_text):
    """Находит все НАСТОЯЩИЕ (не закомментированные) блоки modifier внутри spawn_chance."""
    mods = []
    depth = 0
    i = 0
    while i < len(inner_text):
        if inner_text.startswith('modifier', i):
            # Проверка, что это не часть другого слова и не комментарий
            if i == 0 or not (inner_text[i-1].isalnum() or inner_text[i-1] == '_'):
                line_start = inner_text.rfind('\n', 0, i) + 1
                if '#' not in inner_text[line_start:i]: # Игнорируем закомментированные строки!
                    match = re.match(r'modifier\s*=\s*\{', inner_text[i:])
                    if match:
                        if depth == 0:
                            start = i
                            brace_start = i + match.end() - 1
                            depth_inner = 1
                            j = brace_start + 1
                            while j < len(inner_text) and depth_inner > 0:
                                if inner_text[j] == '{':
                                    depth_inner += 1
                                elif inner_text[j] == '}':
                                    depth_inner -= 1
                                j += 1
                            
                            mods.append({
                                'start': start,
                                'end': j,
                                'text': inner_text[start:j]
                            })
                            i = j
                            continue
        if inner_text[i] == '{':
            depth += 1
        elif inner_text[i] == '}':
            depth -= 1
        i += 1
    return mods

def process_content(content):
    pos = 0
    new_content = ""
    changed = False

    while True:
        sc_block = get_block(content, 'spawn_chance', pos)
        if not sc_block:
            new_content += content[pos:]
            break

        new_content += content[pos:sc_block['start']]
        inner_text = content[sc_block['inner_start']:sc_block['inner_end']]

        mods = find_top_level_modifiers(inner_text)

        if not mods:
            new_content += sc_block['text']
            pos = sc_block['end']
            continue

        zero_mods = []
        other_mods = []
        for m in mods:
            if is_zero_modifier(m['text']):
                zero_mods.append(m)
            else:
                other_mods.append(m)

        if not zero_mods:
            new_content += sc_block['text']
            pos = sc_block['end']
            continue

        # Сортируем: сначала нулевые, потом остальные
        sorted_mods = zero_mods + other_mods

        # Пересобираем текст, заменяя модификаторы на их новые позиции, 
        # сохраняя всё, что находится МЕЖДУ ними (пробелы, комментарии и т.д.)
        new_inner = ""
        last_pos = 0
        for i, m_slot in enumerate(mods):
            new_inner += inner_text[last_pos:m_slot['start']]
            m_repl = sorted_mods[i]
            new_inner += m_repl['text']
            last_pos = m_slot['end']
        new_inner += inner_text[last_pos:]

        new_sc_text = content[sc_block['start']:sc_block['inner_start']] + new_inner + content[sc_block['inner_end']:sc_block['end']]
        
        new_content += new_sc_text
        pos = sc_block['end']
        changed = True

    return new_content, changed

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    target_dir = script_dir
    
    print(f"Сканирую папку: {target_dir}\n")
    
    files = glob.glob(os.path.join(target_dir, "*.txt"))
    
    if not files:
        print("Файлы .txt не найдены в этой папке!")
        input("\nНажмите Enter для выхода...")
        return

    print(f"Найдено файлов .txt: {len(files)}")
    processed_count = 0
    skipped_count = 0
    unchanged_count = 0

    for filepath in files:
        filename = os.path.basename(filepath)
        
        if filename in ['G_nationalist.txt', 'G_pretender.txt']:
            print(f"[ПРОПУЩЕН] {filename} (в списке исключений)")
            skipped_count += 1
            continue

        # Сохраняем оригинальную кодировку (с BOM или без)
        with open(filepath, 'rb') as f:
            raw = f.read(3)
            has_bom = raw == b'\xef\xbb\xbf'
        
        encoding = 'utf-8-sig' if has_bom else 'utf-8'

        try:
            with open(filepath, 'r', encoding=encoding, errors='replace') as f:
                content = f.read()
        except Exception as e:
            print(f"[ОШИБКА] Не удалось прочитать {filename}: {e}")
            continue

        new_content, changed = process_content(content)

        if changed:
            backup_path = filepath + '.bak'
            if not os.path.exists(backup_path):
                shutil.copy2(filepath, backup_path)

            with open(filepath, 'w', encoding=encoding) as f:
                f.write(new_content)
            print(f"[ИЗМЕНЕН] {filename}")
            processed_count += 1
        else:
            unchanged_count += 1

    print(f"\n--- Готово ---")
    print(f"Изменено файлов: {processed_count}")
    print(f"Пропущено (исключения): {skipped_count}")
    print(f"Без изменений: {unchanged_count}")
    print("\nРядом с измененными файлами созданы резервные копии (.bak).")
    input("Нажмите Enter для выхода...")

if __name__ == '__main__':
    main()