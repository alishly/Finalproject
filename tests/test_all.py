import unittest
import sys

from pathlib import Path


# Получаем корневую папку проекта
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Добавляем её в пути поиска Python
sys.path.insert(0, str(PROJECT_DIR))


def run_all_tests() -> unittest.result.TestResult:
    """
    Запускает все тесты проекта.

    :return: Результат выполнения тестов.
    :rtype: unittest.result.TestResult
    """
    test_directory = PROJECT_DIR / "tests"

    test_suite = unittest.defaultTestLoader.discover(
        start_dir=str(test_directory),
        pattern="test_*.py"
    )

    test_runner = unittest.TextTestRunner(verbosity=2)

    return test_runner.run(test_suite)



