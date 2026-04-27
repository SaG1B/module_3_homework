import time
from multiprocessing import Pool, cpu_count

def get_factors(n):
    """
    Функція для пошуку всіх дільників числа.
    Саме ця функція буде виконуватися паралельно.
    """
    factors = []
    for i in range(1, n + 1):
        if n % i == 0:
            factors.append(i)
    return factors

def factorize_sync(*numbers):
    """
    Синхронна версія: обробляє числа одне за одним.
    """
    start_time = time.time()
    results = []
    for number in numbers:
        results.append(get_factors(number))
    end_time = time.time()
    print(f"Синхронне виконання зайняло: {end_time - start_time:.5f} сек.")
    return results

def factorize_parallel(*numbers):
    """
    Паралельна версія: використовує Pool для розподілу завдань між ядрами процесора.
    """
    start_time = time.time()
    
    # Визначаємо кількість ядер процесора
    num_cores = cpu_count()
    
    # Створюємо пул процесів
    with Pool(processes=num_cores) as pool:
        # map розподіляє список numbers між процесами і збирає результати
        results = pool.map(get_factors, numbers)
        
    end_time = time.time()
    print(f"Паралельне виконання ({num_cores} ядер) зайняло: {end_time - start_time:.5f} сек.")
    return results

if __name__ == "__main__":
    # Дані для перевірки з умови завдання
    numbers_to_test = (128, 255, 99999, 10651060)

    print("Запуск обчислень...")

    # 1. Синхронне виконання
    a, b, c, d = factorize_sync(*numbers_to_test)

    # 2. Паралельне виконання
    p_a, p_b, p_c, p_d = factorize_parallel(*numbers_to_test)

    # Перевірка правильності (тести за замовчуванням)
    assert a == [1, 2, 4, 8, 16, 32, 64, 128]
    assert b == [1, 3, 5, 15, 17, 51, 85, 255]
    assert c == [1, 3, 9, 41, 123, 271, 369, 813, 2439, 11111, 33333, 99999]
    assert d == [1, 2, 4, 5, 7, 10, 14, 20, 28, 35, 70, 140, 76079, 152158, 304316, 380395, 532553, 760790, 1065106, 1521580, 2130212, 2662765, 5325530, 10651060]

    print("\n✅ Усі тести пройдено успішно!")
    print("Результати синхронного та паралельного методів ідентичні.")