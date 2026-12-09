import unittest

from cities import get_city_names, get_city_by_name


class TestCities(unittest.TestCase):
    """Тесты для работы со списком городов."""

    def test_city_names_not_empty(self) -> None:
        """
        Проверяет, что список городов не пустой.

        :return: None
        :rtype: None
        """
        cities = get_city_names()

        self.assertGreater(len(cities), 0)

    def test_city_names_count(self) -> None:
        """
        Проверяет, что в списке не менее 20 городов.

        :return: None
        :rtype: None
        """
        cities = get_city_names()

        self.assertGreaterEqual(len(cities), 20)

    def test_moscow_exists(self) -> None:
        """
        Проверяет наличие Москвы в списке городов.

        :return: None
        :rtype: None
        """
        city = get_city_by_name("Москва")

        self.assertIsNotNone(city)
        self.assertEqual(city["name"], "Москва")

    def test_search_is_case_insensitive(self) -> None:
        """
        Проверяет поиск города без учёта регистра.

        :return: None
        :rtype: None
        """
        city = get_city_by_name("мОскВа")

        self.assertIsNotNone(city)
        self.assertEqual(city["name"], "Москва")

    def test_unknown_city(self) -> None:
        """
        Проверяет результат поиска несуществующего города.

        :return: None
        :rtype: None
        """
        city = get_city_by_name("Несуществующий город")

        self.assertIsNone(city)

    def test_city_coordinates(self) -> None:
        """
        Проверяет наличие координат у найденного города.

        :return: None
        :rtype: None
        """
        city = get_city_by_name("Москва")

        self.assertIsNotNone(city)
        self.assertIn("latitude", city)
        self.assertIn("longitude", city)



