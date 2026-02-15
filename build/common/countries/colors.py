import os
import re
import random
from pathlib import Path
from typing import List, Tuple, Set


class FileColorShifter:
    """Класс для замены цвета в указанных файлах"""
    
    # Базовые цвета в RGB
    BASE_COLORS = {
        'красный': (255, 0, 0),
        'зеленый': (0, 255, 0),
        'синий': (0, 0, 255),
        'желтый': (255, 255, 0),
        'голубой': (0, 255, 255),
        'пурпурный': (255, 0, 255),
        'белый': (255, 255, 255),
        'черный': (0, 0, 0),
        'оранжевый': (255, 165, 0),
        'фиолетовый': (128, 0, 128),
        'розовый': (255, 192, 203),
        'коричневый': (165, 42, 42),
        'серый': (128, 128, 128),
        'лаймовый': (50, 205, 50),
        'бирюзовый': (64, 224, 208),
        'салатовый': (152, 251, 152),
        'изумрудный': (80, 200, 120),
        'оливковый': (128, 128, 0),
    }
    
    def __init__(self, base_color: str, variation: int = 60):
        """
        Инициализация с базовым цветом
        
        Args:
            base_color: базовый цвет (ключ из BASE_COLORS или RGB в формате 'r,g,b')
            variation: разброс значений для каждого канала (0-255)
        """
        self.variation = min(max(variation, 0), 255)
        self.base_rgb = self._parse_color(base_color)
        self.used_colors: Set[Tuple[int, int, int]] = set()
        
    def _parse_color(self, color_str: str) -> Tuple[int, int, int]:
        """Парсинг цвета из строки"""
        color_str = color_str.lower().strip()
        
        # Если цвет из словаря
        if color_str in self.BASE_COLORS:
            return self.BASE_COLORS[color_str]
        
        # Если RGB в формате "r,g,b"
        if re.match(r'^\d{1,3},\d{1,3},\d{1,3}$', color_str):
            r, g, b = map(int, color_str.split(','))
            return (
                min(max(r, 0), 255),
                min(max(g, 0), 255),
                min(max(b, 0), 255)
            )
        
        # Если hex цвет
        if re.match(r'^#[0-9a-fA-F]{6}$', color_str):
            return (
                int(color_str[1:3], 16),
                int(color_str[3:5], 16),
                int(color_str[5:7], 16)
            )
        
        raise ValueError(f"Неизвестный формат цвета: {color_str}")
    
    def generate_unique_shade(self) -> Tuple[int, int, int]:
        """Генерация уникального оттенка базового цвета"""
        max_attempts = 500
        
        for _ in range(max_attempts):
            # Генерируем случайные отклонения
            r = random.randint(
                max(0, self.base_rgb[0] - self.variation),
                min(255, self.base_rgb[0] + self.variation)
            )
            g = random.randint(
                max(0, self.base_rgb[1] - self.variation),
                min(255, self.base_rgb[1] + self.variation)
            )
            b = random.randint(
                max(0, self.base_rgb[2] - self.variation),
                min(255, self.base_rgb[2] + self.variation)
            )
            
            new_color = (r, g, b)
            
            # Проверяем, не использовался ли этот цвет
            if new_color not in self.used_colors:
                self.used_colors.add(new_color)
                return new_color
        
        # Если не удалось сгенерировать уникальный цвет, генерируем случайный
        fallback_color = (
            random.randint(max(0, self.base_rgb[0] - self.variation), min(255, self.base_rgb[0] + self.variation)),
            random.randint(max(0, self.base_rgb[1] - self.variation), min(255, self.base_rgb[1] + self.variation)),
            random.randint(max(0, self.base_rgb[2] - self.variation), min(255, self.base_rgb[2] + self.variation))
        )
        self.used_colors.add(fallback_color)
        return fallback_color
    
    def find_color_line(self, content: str) -> Tuple[int, int, Tuple[int, int, int]]:
        """
        Находит строку с цветом в формате 'color = { r g b }'
        
        Returns:
            Кортеж: (начало строки, конец строки, (r, g, b)) или (None, None, None)
        """
        # Паттерн для поиска строки с цветом
        # Поддерживает различные варианты пробелов
        patterns = [
            r'color\s*=\s*\{\s*(\d{1,3})\s+(\d{1,3})\s+(\d{1,3})\s*\}',
            r'color\s*=\s*\{\s*(\d{1,3})\s+(\d{1,3})\s+(\d{1,3})\s+\}',
            r'color\s*=\s*\{\s*(\d{1,3})\s+(\d{1,3})\s+(\d{1,3})\s*\}.?',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                # Ищем начало и конец всей строки, содержащей этот цвет
                line_start = content.rfind('\n', 0, match.start()) + 1
                line_end = content.find('\n', match.end())
                if line_end == -1:
                    line_end = len(content)
                
                old_color = (
                    int(match.group(1)),
                    int(match.group(2)),
                    int(match.group(3))
                )
                
                return line_start, line_end, old_color
        
        return None, None, None
    
    def replace_color_in_file(self, file_path: Path, new_color: Tuple[int, int, int]) -> bool:
        """Заменяет цвет в файле и возвращает True, если изменения были внесены"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            line_start, line_end, old_color = self.find_color_line(content)
            
            if line_start is None:
                print(f"    ❌ В файле {file_path.name} не найдена строка с цветом")
                return False
            
            # Получаем исходную строку
            old_line = content[line_start:line_end]
            
            # Создаем новую строку с новым цветом
            # Сохраняем оригинальный форматирование
            color_match = re.search(r'\{\s*\d+\s+\d+\s+\d+\s*\}', old_line)
            if color_match:
                new_color_str = f"{{ {new_color[0]} {new_color[1]} {new_color[2]} }}"
                new_line = old_line[:color_match.start()] + new_color_str + old_line[color_match.end():]
            else:
                # Fallback: простая замена
                new_line = f"color = {{ {new_color[0]} {new_color[1]} {new_color[2]} }}"
            
            # Заменяем строку в содержимом
            new_content = content[:line_start] + new_line + content[line_end:]
            
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(new_content)
            
            print(f"    ✅ Замена: RGB{old_color} -> RGB{new_color}")
            return True
            
        except UnicodeDecodeError:
            print(f"    ❌ Файл {file_path.name} не является текстовым файлом в UTF-8")
            return False
        except Exception as e:
            print(f"    ❌ Ошибка при обработке файла {file_path.name}: {e}")
            return False
    
    def process_files(self, file_names: List[str]):
        """
        Обрабатывает указанные файлы
        
        Args:
            file_names: список имен файлов (без расширения .txt)
        """
        current_dir = Path.cwd()
        processed_count = 0
        
        print(f"📁 Текущая папка: {current_dir}")
        print(f"🎨 Базовый цвет: RGB{self.base_rgb}")
        print(f"📏 Разброс: {self.variation}")
        print(f"📋 Файлы для обработки: {', '.join(file_names)}")
        print("-" * 50)
        
        for file_name in file_names:
            # Добавляем .txt если нет расширения
            if not file_name.lower().endswith('.txt'):
                file_name_txt = file_name + '.txt'
            else:
                file_name_txt = file_name
                file_name = file_name[:-4]  # Убираем .txt для отображения
            
            file_path = current_dir / file_name_txt
            
            if not file_path.exists():
                print(f"❌ Файл {file_name_txt} не найден")
                continue
            
            print(f"\n🔧 Обработка файла: {file_name_txt}")
            
            # Генерируем уникальный цвет для этого файла
            new_color = self.generate_unique_shade()
            
            # Заменяем цвет в файле
            if self.replace_color_in_file(file_path, new_color):
                processed_count += 1
        
        print("\n" + "=" * 50)
        if processed_count > 0:
            print(f"✅ Обработка завершена! Обновлено файлов: {processed_count}")
            
            # Показываем использованные цвета
            print(f"\n🎨 Использованные цвета:")
            for i, color in enumerate(self.used_colors, 1):
                print(f"  {i}. RGB{color}")
        else:
            print("ℹ️  Ни один файл не был изменен")


def main():
    """Главная функция с интерактивным интерфейсом"""
    print("🎨 СКРИПТ ДЛЯ ЗАМЕНЫ ЦВЕТА В ФАЙЛАХ")
    print("=" * 50)
    print("Пример команды: зеленый France Foix Flanders")
    print("               цвет файл1 файл2 файл3")
    print("=" * 50)
    
    while True:
        try:
            # Ввод команды
            command = input("\nВведите команду (цвет и имена файлов через пробел): ").strip()
            
            if not command:
                print("❌ Команда не может быть пустой")
                continue
            
            parts = command.split()
            if len(parts) < 2:
                print("❌ Формат: цвет файл1 [файл2 файл3 ...]")
                print("   Пример: зеленый France Foix Flanders")
                continue
            
            base_color = parts[0]
            file_names = parts[1:]
            
            # Проверка существования цвета
            shifter = FileColorShifter(base_color)
            
            # Настройка параметров
            print(f"\n⚙️  Настройка параметров")
            print(f"Цвет: {base_color} (RGB{shifter.base_rgb})")
            
            while True:
                try:
                    variation_input = input(f"Разброс цвета (0-255, по умолчанию {shifter.variation}): ").strip()
                    if variation_input:
                        variation = int(variation_input)
                        if 0 <= variation <= 255:
                            shifter.variation = variation
                            break
                        else:
                            print("❌ Разброс должен быть от 0 до 255")
                    else:
                        break
                except ValueError:
                    print("❌ Введите число от 0 до 255")
            
            # Проверка существования файлов
            current_dir = Path.cwd()
            missing_files = []
            
            for file_name in file_names:
                if not file_name.lower().endswith('.txt'):
                    file_name_txt = file_name + '.txt'
                else:
                    file_name_txt = file_name
                
                if not (current_dir / file_name_txt).exists():
                    missing_files.append(file_name_txt)
            
            if missing_files:
                print(f"\n⚠️  Внимание! Следующие файлы не найдены:")
                for file in missing_files:
                    print(f"   • {file}")
                
                confirm = input("Продолжить обработку остальных файлов? (да/нет): ").strip().lower()
                if confirm not in ['да', 'д', 'y', 'yes']:
                    print("❌ Отменено")
                    continue
            
            # Подтверждение
            confirm = input(f"\n⚠️  Начать обработку {len(file_names)} файлов? (да/нет): ").strip().lower()
            
            if confirm in ['да', 'д', 'y', 'yes']:
                print("\n🚀 Начинаю обработку...")
                shifter.process_files(file_names)
                
                # Предложение продолжить
                again = input("\n🔄 Обработать другие файлы? (да/нет): ").strip().lower()
                if again not in ['да', 'д', 'y', 'yes']:
                    print("\n👋 Завершение работы")
                    break
            else:
                print("❌ Отменено")
                
        except ValueError as e:
            print(f"❌ Ошибка: {e}")
            print("Доступные цвета:", ", ".join(FileColorShifter.BASE_COLORS.keys()))
        except KeyboardInterrupt:
            print("\n\n👋 Завершение работы")
            break
        except Exception as e:
            print(f"❌ Неожиданная ошибка: {e}")


def quick_mode():
    """Режим быстрого запуска с аргументами командной строки"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Замена цвета в указанных файлах')
    parser.add_argument('command', nargs='+', 
                       help='Цвет и имена файлов для обработки (например: зеленый France Foix)')
    parser.add_argument('--variation', '-v', type=int, default=60,
                       help='Разброс значений цвета (0-255, по умолчанию 60)')
    
    args = parser.parse_args()
    
    if len(args.command) < 2:
        print("❌ Ошибка: нужно указать цвет и хотя бы одно имя файла")
        print("Пример: python script.py зеленый France Foix")
        return
    
    base_color = args.command[0]
    file_names = args.command[1:]
    
    try:
        shifter = FileColorShifter(base_color, args.variation)
        print(f"🎨 Базовый цвет: {base_color} (RGB{shifter.base_rgb})")
        print(f"📁 Файлы: {', '.join(file_names)}")
        print(f"📏 Разброс: {args.variation}")
        print("-" * 50)
        
        shifter.process_files(file_names)
        
    except ValueError as e:
        print(f"❌ Ошибка: {e}")
        print("Доступные цвета:", ", ".join(FileColorShifter.BASE_COLORS.keys()))


def batch_mode():
    """Режим для пакетной обработки из файла"""
    print("📋 РЕЖИМ ПАКЕТНОЙ ОБРАБОТКИ")
    print("=" * 50)
    
    # Ввод базового цвета
    while True:
        try:
            base_color = input("Введите базовый цвет: ").strip()
            shifter = FileColorShifter(base_color)
            break
        except ValueError as e:
            print(f"❌ Ошибка: {e}")
            print("Доступные цвета:", ", ".join(FileColorShifter.BASE_COLORS.keys()))
    
    # Настройка разброса
    while True:
        try:
            variation_input = input(f"Разброс цвета (0-255, по умолчанию {shifter.variation}): ").strip()
            if variation_input:
                variation = int(variation_input)
                if 0 <= variation <= 255:
                    shifter.variation = variation
                    break
                else:
                    print("❌ Разброс должен быть от 0 до 255")
            else:
                break
        except ValueError:
            print("❌ Введите число от 0 до 255")
    
    # Загрузка списка файлов
    list_file = input("Введите имя файла со списком (или Enter для ручного ввода): ").strip()
    
    if list_file:
        try:
            with open(list_file, 'r', encoding='utf-8') as f:
                file_names = [line.strip() for line in f if line.strip()]
            print(f"📖 Загружено {len(file_names)} файлов из {list_file}")
        except FileNotFoundError:
            print(f"❌ Файл {list_file} не найден")
            file_names = []
    else:
        print("\nВведите имена файлов (по одному в строке). Пустая строка - завершение ввода:")
        file_names = []
        while True:
            file_name = input(f"Файл {len(file_names) + 1}: ").strip()
            if not file_name:
                break
            file_names.append(file_name)
    
    if not file_names:
        print("❌ Нет файлов для обработки")
        return
    
    print(f"\n🎯 Будет обработано {len(file_names)} файлов")
    shifter.process_files(file_names)


if __name__ == "__main__":
    import sys
    
    print("🎨 СКРИПТ ДЛЯ ЗАМЕНЫ ЦВЕТА В ФАЙЛАХ")
    print("=" * 50)
    
    if len(sys.argv) > 1:
        if sys.argv[1] == '--batch':
            # Пакетный режим
            batch_mode()
        else:
            # Быстрый режим с аргументами
            quick_mode()
    else:
        # Выбор режима
        print("\nВыберите режим работы:")
        print("1. Интерактивный режим")
        print("2. Быстрый запуск (командная строка)")
        print("3. Пакетный режим (из файла)")
        
        choice = input("\nВаш выбор (1-3): ").strip()
        
        if choice == '1':
            main()
        elif choice == '2':
            print("\nПример: python script.py зеленый France Foix Flanders")
            command = input("Введите команду: ").strip()
            if command:
                args = command.split()
                sys.argv = [sys.argv[0]] + args
                quick_mode()
            else:
                print("❌ Команда не введена")
        elif choice == '3':
            batch_mode()
        else:
            print("❌ Неверный выбор")