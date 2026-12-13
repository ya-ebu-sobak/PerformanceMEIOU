import os
import re

def extract_event_gfx_names():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    output_file = os.path.join(current_dir, "event_gfx_names_list.txt")
    
    # Регулярное выражение для поиска чистого имени внутри кавычек
    pattern = re.compile(r'name\s*=\s*["\']([^"\']+)["\']')
    
    gfx_names = []
    
    print("Сканирование файлов eventpictures...")
    
    for root, dirs, files in os.walk(current_dir):
        for file in files:
            # ПРОВЕРКА: файл должен быть .gfx И содержать 'eventpictures' в названии
            if file.lower().endswith('.gfx') and 'eventpictures' in file.lower():
                file_path = os.path.join(root, file)
                print(f"Читаю файл: {file}")
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        for line in f:
                            match = pattern.search(line)
                            if match:
                                gfx_names.append(match.group(1))
                except Exception as e:
                    print(f"Ошибка при чтении файла {file}: {e}")

    # Сортируем и убираем дубликаты
    gfx_names = sorted(list(set(gfx_names)))
    
    with open(output_file, 'w', encoding='utf-8') as out:
        for name in gfx_names:
            out.write(name + "\n")
            
    print(f"\nУспешно! Извлечено {len(gfx_names)} имён картинок ивентов.")
    print(f"Результат сохранен в: {output_file}")

if __name__ == "__main__":
    extract_event_gfx_names()
    input("\nНажмите Enter для выхода...")
