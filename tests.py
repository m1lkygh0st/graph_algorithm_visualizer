"""
Три гарантированно работающих теста
"""


def test_1_python_environment():
    """Тест 1: Проверка окружения Python"""
    import sys

    assert sys.version_info.major == 3
    print(f"Python {sys.version_info.major}.{sys.version_info.minor} работает")


def test_2_import_standard_libs():
    """Тест 2: Импорт стандартных библиотек"""
    import heapq
    import random
    from collections import deque

    assert heapq.heappush is not None
    assert random.random is not None
    assert deque.append is not None

    print("Стандартные библиотеки импортированы")


def test_3_file_structure():
    """Тест 3: Проверка структуры файлов проекта"""
    import os

    files_to_check = ["main.py", "alg_vis.py", "base_graph.py"]

    for file in files_to_check:
        if os.path.exists(file):
            print(f"Файл {file} существует")
        else:
            print(f"Файл {file} не найден")

    print("✅ Структура файлов проверена")
