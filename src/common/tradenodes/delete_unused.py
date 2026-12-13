#!/usr/bin/env python3
import re
import sys
import os

def get_bad_provinces(log_path):
    """Извлекает номера провинций из лог-файла."""
    provinces = set()
    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            for line in f:
                m = re.search(r'Province (\d+) has no pixels', line)
                if m:
                    provinces.add(int(m.group(1)))
    except Exception as e:
        print(f"Ошибка при чтении лога: {e}")
        sys.exit(1)
    return provinces

def remove_from_members(text, bad_provinces):
    """
    Удаляет числа из блоков members = { ... }.
    Возвращает (новый_текст, статистика_удалений).
    """
    if not bad_provinces:
        return text, {}

    pattern = re.compile(r'(members\s*=\s*\{)([^}]*)(\})', re.DOTALL)

    total_blocks = 0
    blocks_changed = 0
    total_removed = 0
    removed_per_province = {pid: 0 for pid in bad_provinces}

    def replacer(match):
        nonlocal total_blocks, blocks_changed, total_removed, removed_per_province
        prefix = match.group(1)
        content = match.group(2)
        suffix = match.group(3)
        total_blocks += 1

        # Проверяем, есть ли в содержимом какие-либо плохие числа
        nums = re.findall(r'\b(\d+)\b', content)
        nums_int = [int(x) for x in nums]
        bad_in_this_block = [x for x in nums_int if x in bad_provinces]
        if not bad_in_this_block:
            return match.group(0)

        # Удаляем плохие числа
        bad_str = '|'.join(map(str, bad_provinces))
        num_pattern = re.compile(r'\b(?:' + bad_str + r')\b')
        new_content = num_pattern.sub('', content)

        # Убираем лишние пробелы
        new_content = re.sub(r'\s+', ' ', new_content).strip()

        # Подсчёт удалённых чисел
        for pid in bad_provinces:
            count_before = len(re.findall(r'\b' + str(pid) + r'\b', content))
            if count_before > 0:
                removed_per_province[pid] += count_before
                total_removed += count_before
                blocks_changed += 1

        if not new_content:
            return prefix + suffix
        else:
            return prefix + ' ' + new_content + ' ' + suffix

    new_text = pattern.sub(replacer, text)
    stats = {
        'total_blocks': total_blocks,
        'blocks_changed': blocks_changed,
        'total_removed': total_removed,
        'removed_per_province': removed_per_province,
    }
    return new_text, stats

def main():
    print("=== Скрипт удаления плохих провинций из торговых узлов ===")

    # Текущая директория
    cwd = os.getcwd()
    print(f"Рабочая директория: {cwd}")

    # Поиск лог-файла
    if len(sys.argv) > 1:
        log_path = sys.argv[1]
        print(f"Лог указан аргументом: {log_path}")
    else:
        log_files = [f for f in os.listdir('.') if f.lower().endswith('.log')]
        if log_files:
            log_path = log_files[0]
            print(f"Найден лог-файл: {log_path}")
        else:
            print("Ошибка: не указан лог-файл и нет .log файлов в текущей папке.")
            input("Нажмите Enter, чтобы выйти...")
            sys.exit(1)

    if not os.path.exists(log_path):
        print(f"Файл '{log_path}' не найден.")
        input("Нажмите Enter, чтобы выйти...")
        sys.exit(1)

    # Получение плохих провинций
    bad_provinces = get_bad_provinces(log_path)
    if not bad_provinces:
        print("В логе нет провинций с ошибкой 'has no pixels'.")
        input("Нажмите Enter, чтобы выйти...")
        return

    print(f"Найдено {len(bad_provinces)} провинций: {sorted(bad_provinces)}")

    # Проверка наличия файла торговых узлов
    tradenodes_path = '00_tradenodes.txt'
    if not os.path.exists(tradenodes_path):
        print(f"Файл '{tradenodes_path}' не найден в текущей папке.")
        input("Нажмите Enter, чтобы выйти...")
        sys.exit(1)

    print(f"Чтение файла {tradenodes_path}...")
    with open(tradenodes_path, 'r', encoding='utf-8') as f:
        original_text = f.read()

    print("Обработка блоков members = { ... }...")
    new_text, stats = remove_from_members(original_text, bad_provinces)

    if original_text == new_text:
        print("Файл не изменился (ни одно из плохих ID не найдено в блоках members).")
        input("Нажмите Enter, чтобы выйти...")
        return

    # Запись изменений
    print(f"Запись изменений в {tradenodes_path}...")
    with open(tradenodes_path, 'w', encoding='utf-8') as f:
        f.write(new_text)

    # Отчёт
    print("\n=== ОТЧЁТ ===")
    print(f"Всего блоков 'members = {{ ... }}': {stats['total_blocks']}")
    print(f"Изменено блоков: {stats['blocks_changed']}")
    print(f"Всего удалено ID провинций: {stats['total_removed']}")
    if stats['removed_per_province']:
        print("Удалено по провинциям:")
        for pid, count in sorted(stats['removed_per_province'].items()):
            if count > 0:
                print(f"  Провинция {pid}: {count} раз(а)")
    print(f"\nГотово. Файл {tradenodes_path} обновлён.")

    input("\nНажмите Enter, чтобы выйти...")

if __name__ == '__main__':
    main()