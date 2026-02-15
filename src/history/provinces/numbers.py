import os
import re

def extract_numbers_from_filenames():
    # Получаем список всех файлов в текущей директории
    files = os.listdir('.')
    
    numbers = []
    
    # Регулярное выражение для поиска чисел в начале названия файла
    # Ищет число, за которым следует пробел, тире, пробел и остальное название
    pattern = r'^(\d+)\s*-\s*.+\.txt$'
    
    for filename in files:
        # Проверяем, соответствует ли имя файла нашему шаблону
        match = re.match(pattern, filename)
        if match:
            # Извлекаем число из названия файла
            number = match.group(1)
            numbers.append(number)
    
    # Сортируем числа как целые числа (чтобы 2392 шло после 91, а не до)
    numbers.sort(key=int)
    
    # Выводим результат через пробел одной строкой
    print(' '.join(numbers))

if __name__ == "__main__":
    extract_numbers_from_filenames()