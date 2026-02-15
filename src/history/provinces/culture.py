#!/usr/bin/env python3
import sys
import os
import re

def process_file(filepath, culture, owners):
    """Обрабатывает один файл"""
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    changed = False
    owner_found = False
    first_owner_value = None
    
    # Ищем первого владельца
    for i, line in enumerate(lines):
        if line.strip().startswith('owner'):
            # Извлекаем значение owner
            match = re.search(r'owner\s*=\s*(\w+)', line)
            if match:
                first_owner_value = match.group(1)
                # Проверяем, есть ли этот owner в списке
                if first_owner_value in owners:
                    owner_found = True
                break  # Нашли первого owner, выходим
    
    # Если нужный owner найден первым, ищем и заменяем culture
    if owner_found:
        for i, line in enumerate(lines):
            if line.strip().startswith('culture'):
                # Заменяем строку с culture
                lines[i] = f'culture = {culture}\n'
                changed = True
                break
    
    # Если были изменения, записываем файл
    if changed:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        return True
    
    return False

def main():
    if len(sys.argv) < 3:
        print("Использование: python script.py <culture> <owner1> [owner2 owner3 ...]")
        print("Пример: python script.py finnish FLA FRA BOU BUR")
        sys.exit(1)
    
    culture = sys.argv[1]
    owners = set(sys.argv[2:])  # Используем set для быстрого поиска
    
    print(f"Культура для замены: {culture}")
    print(f"Теги стран для поиска: {', '.join(owners)}")
    
    # Получаем все файлы в текущей директории и поддиректориях
    changed_count = 0
    
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.txt'):  # Можно изменить на нужное расширение
                filepath = os.path.join(root, file)
                try:
                    if process_file(filepath, culture, owners):
                        print(f"Изменен: {filepath}")
                        changed_count += 1
                except Exception as e:
                    print(f"Ошибка при обработке {filepath}: {e}")
    
    print(f"\nГотово! Изменено файлов: {changed_count}")

if __name__ == "__main__":
    main()