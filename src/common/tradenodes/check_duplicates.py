import re
from collections import defaultdict

def find_members_blocks(text):
    """Находит все блоки members = { ... } и возвращает список (имя_узла, список_ID)."""
    results = []
    # Ищем узел вида node_name = { ... }
    node_pattern = re.compile(r'^([a-zA-Z0-9_]+)\s*=\s*\{', re.MULTILINE)
    pos = 0
    while True:
        m = node_pattern.search(text, pos)
        if not m:
            break
        node_name = m.group(1)
        start = m.end()
        # Ищем закрывающую скобку
        brace_count = 1
        end = start
        while brace_count > 0 and end < len(text):
            if text[end] == '{':
                brace_count += 1
            elif text[end] == '}':
                brace_count -= 1
            end += 1
        node_content = text[start:end-1]
        # Ищем внутри members = { ... }
        members_match = re.search(r'members\s*=\s*\{(.*?)\}', node_content, re.DOTALL)
        if members_match:
            ids_str = members_match.group(1)
            ids = re.findall(r'\b\d+\b', ids_str)
            if ids:
                results.append((node_name, ids))
        pos = end
    return results

def main():
    filename = '00_tradenodes.txt'
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            text = f.read()
    except FileNotFoundError:
        print(f"Ошибка: файл {filename} не найден в текущей папке.")
        print("Текущая директория:", os.getcwd())
        return
    except Exception as e:
        print(f"Ошибка при чтении файла: {e}")
        return

    # Собираем все блоки
    blocks = find_members_blocks(text)
    if not blocks:
        print("Не найдено ни одного блока members = { ... }.")
        return

    # Словарь: province_id -> список узлов
    province_to_nodes = defaultdict(list)
    for node_name, ids in blocks:
        for pid in ids:
            province_to_nodes[pid].append(node_name)

    duplicates = {pid: nodes for pid, nodes in province_to_nodes.items() if len(nodes) > 1}

    if not duplicates:
        print("✅ Дубликатов не найдено.")
    else:
        print(f"🔍 Найдено {len(duplicates)} дублирующихся ID:\n")
        for pid, nodes in sorted(duplicates.items(), key=lambda x: int(x[0])):
            print(f"   ID {pid}: встречается в узлах: {', '.join(nodes)}")

if __name__ == '__main__':
    import os
    main()
    input("Нажмите Enter, чтобы закрыть окно...")  # Чтобы окно не закрывалось в CMD при двойном клике