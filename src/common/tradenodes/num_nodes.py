import re

def parse_tradenodes(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Паттерн для поиска строк с названиями узлов
    pattern = r'^\s*([a-zA-Z_]+_node)\s*='
    
    # Словарь для преобразования имен узлов (на основе вашего примера)
    name_mapping = {
        'texas_node': 'Gulf of Tehuantepec',
        'west_mexico_node': 'Western Valley', 
        'guatemala_node': 'Valley of Mexico',
        # Основной список из вашего примера
        'west_mexico_node': 'Western Valley',
        'texas_node': 'Gulf of Tehuantepec',
        'guatemala_node': 'Valley of Mexico',
        'amazonas_node': 'Amazonia',
        # Добавьте другие соответствия по мере необходимости
    }
    
    results = []
    for line in content.splitlines():
        match = re.match(pattern, line)
        if match:
            node_name = match.group(1)
            # Используем маппинг или преобразуем по умолчанию
            if node_name in name_mapping:
                formatted_name = name_mapping[node_name]
            else:
                # Преобразование по умолчанию
                formatted_name = node_name.replace('_node', '').replace('_', ' ').title()
            results.append(formatted_name)
    
    # Формируем строку результата с порядковыми номерами
    output_lines = []
    for i, name in enumerate(results, 1):
        output_lines.append(f"'{name}': {i}")
    
    # Разбиваем вывод на группы для удобства чтения (как в вашем примере)
    output = ''
    for i in range(0, len(output_lines), 8):  # 8 элементов в строке
        output += ', '.join(output_lines[i:i+8]) + ',\n                '
    
    # Убираем последнюю запятую и перенос
    output = output.rstrip(',\n                ').rstrip()
    
    return output

# Основная часть скрипта
if __name__ == "__main__":
    file_path = "00_tradenodes.txt"
    try:
        result = parse_tradenodes(file_path)
        print("Результат:")
        print(result)
    except FileNotFoundError:
        print(f"Файл {file_path} не найден.")
    except Exception as e:
        print(f"Произошла ошибка: {e}")