import argparse
from pathlib import Path
from shutil import copy2
from threading import Thread, Semaphore
import logging

# Налаштування логування, щоб бачити роботу потоків у терміналі
logging.basicConfig(level=logging.INFO, format="%(threadName)s: %(message)s")

def copy_file(file: Path, target_dir: Path, semaphore: Semaphore):
    """
    Функція для копіювання одного файлу у відповідну папку за розширенням.
    """
    # Отримуємо розширення (наприклад, 'jpg', 'png')
    ext = file.suffix[1:].lower() or "other"
    
    # Створюємо шлях цільової папки (наприклад, dist/jpg)
    destination_folder = target_dir / ext
    
    # Використовуємо семафор для безпечного створення папок та копіювання
    with semaphore:
        destination_folder.mkdir(parents=True, exist_ok=True)
        try:
            copy2(file, destination_folder / file.name)
            logging.info(f"Скопійовано {file.name} у {ext}")
        except Exception as e:
            logging.error(f"Помилка копіювання {file.name}: {e}")

def recursive_search(source: Path, target: Path, semaphore: Semaphore):
    """
    Рекурсивна функція, яка обходить папки та запускає потоки для кожного файлу.
    """
    threads = []
    
    try:
        for item in source.iterdir():
            if item.is_dir():
                # Якщо це папка — запускаємо новий потік для її обходу (завдання вимагає паралельний обхід)
                t = Thread(target=recursive_search, args=(item, target, semaphore))
                t.start()
                threads.append(t)
            elif item.is_file():
                # Якщо це файл — запускаємо потік для його копіювання
                t = Thread(target=copy_file, args=(item, target, semaphore))
                t.start()
                threads.append(t)
    except PermissionError:
        logging.error(f"Немає доступу до папки: {source}")

    # Чекаємо завершення всіх потоків у цій директорії
    for t in threads:
        t.join()

def main():
    # Налаштування аргументів командного рядка
    parser = argparse.ArgumentParser(description="Сортування файлів за розширенням (багатопотоковість)")
    parser.add_argument("source", type=Path, help="Шлях до вихідної директорії (Хлам)")
    parser.add_argument("output", type=Path, nargs="?", default=Path("dist"), help="Шлях до цільової директорії (за замовчуванням dist)")
    
    args = parser.parse_args()

    # Перевірка чи існує папка, яку треба сортувати
    if not args.source.exists() or not args.source.is_dir():
        print(f"Помилка: Директорія '{args.source}' не знайдена.")
        return

    # Semaphore(10) обмежує кількість одночасних операцій, щоб не перевантажити диск
    semaphore = Semaphore(10)
    
    print(f"Починаємо сортування з '{args.source}' у '{args.output}'...")
    recursive_search(args.source, args.output, semaphore)
    print("Сортування завершено!")

if __name__ == "__main__":
    main()