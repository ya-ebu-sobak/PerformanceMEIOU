import os
import re

def clone_province_data():
    # Автоматически определяем папку, где лежит сам скрипт
    current_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"Работаем в папке: {current_dir}\n")

    # Запрос данных у пользователя
    source_input = input("Введите номер исходного файла (например, 747): ").strip()
    target_input = input("Введите номера целевых файлов через пробел (например, 3696 123): ").strip()
    
    target_ids = target_input.split()
    if not source_input or not target_ids:
        print("❌ Ошибка: Вы не ввели номера файлов.")
        return

    # Получаем список всех файлов в папке скрипта
    all_files = os.listdir(current_dir)
    
    # НОВОЕ ПРАВИЛО ПОИСКА: Номер файла + ИЛИ (пробел и дефис) ИЛИ (сразу точка перед txt)
    # Это исключит файлы вроде 7477.txt, но найдет и "747.txt", и "747 - Changtang.txt"
    source_pattern = re.compile(rf"^{source_input}(\s*-|\.txt$)")
    
    source_file = None
    for file in all_files:
        if file.endswith('.txt') and source_pattern.match(file):
            source_file = file
            break
            
    if not source_file:
        print(f"❌ Ошибка: Файл с номером '{source_input}' НЕ НАЙДЕН в этой папке!")
        print("Проверьте, что файл называется, например, '747.txt' или '747 - название.txt'")
        return

    # Полный путь к исходному файлу
    source_path = os.path.join(current_dir, source_file)

    # Читаем данные из файла-источника
    try:
        with open(source_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
    except Exception as e:
        print(f"❌ Не удалось прочитать файл {source_file}: {e}")
        return

    print(f"\n✅ Найден файл-источник: {source_file}")
    print("Начинаю копирование...")

    # Перезаписываем или создаем целевые файлы
    for target_id in target_ids:
        # Для целевых файлов ищем совпадение по такому же умному правилу
        target_pattern = re.compile(rf"^{target_id}(\s*-|\.txt$)")
        target_file = None
        
        for file in all_files:
            if file.endswith('.txt') and target_pattern.match(file):
                target_file = file
                break
        
        # Если существующий файл (с текстом или без) не найден — создаем просто "номер.txt"
        if not target_file:
            target_file = f"{target_id}.txt"
            print(f"ℹ️ Файл для ID {target_id} не найден. Создаю новый: {target_file}")
        else:
            print(f"ℹ️ Найден существующий файл: {target_file}. Перезаписываю...")

        # Полный путь для записи
        target_path = os.path.join(current_dir, target_file)

        try:
            with open(target_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  --> Успешно записано!")
        except Exception as e:
            print(f"❌ Ошибка при записи в файл {target_file}: {e}")

if __name__ == "__main__":
    clone_province_data()
    input("\nНажмите Enter, чтобы закрыть программу...")
