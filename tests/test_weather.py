import unittest
from unittest.mock import patch, Mock

from api.weather import get_weather


class TestWeather(unittest.TestCase):
    """Тесты для получения погодных данных."""

    @patch("api.weather.requests.get")
    def test_get_weather_success(self, mock_get: Mock) -> None:
        """
        Проверяет успешное получение погоды.

        :param mock_get: Имитация HTTP-запроса.
        :return: None
        :rtype: None
        """
        mock_response = Mock()
        mock_response.json.return_value = {
            "current": {
                "temperature_2m": 10.5,
                "relative_humidity_2m": 70
            }
        }
        mock_get.return_value = mock_response

        result = get_weather(55.7558, 37.6173)

        self.assertEqual(result["temperature_2m"], 10.5)
        self.assertEqual(result["relative_humidity_2m"], 70)
        mock_get.assert_called_once()

    @patch("api.weather.requests.get")
    def test_coordinates_are_passed(self, mock_get: Mock) -> None:
        """
        Проверяет передачу координат в запрос.

        :param mock_get: Имитация HTTP-запроса.
        :return: None
        :rtype: None
        """
        mock_response = Mock()
        mock_response.json.return_value = {"current": {}}
        mock_get.return_value = mock_response

        get_weather(55.7558, 37.6173)

        request_params = mock_get.call_args.kwargs["params"]

        self.assertEqual(request_params["latitude"], 55.7558)
        self.assertEqual(request_params["longitude"], 37.6173)

    @patch("api.weather.requests.get")
    def test_connection_error(self, mock_get: Mock) -> None:
        """
        Проверяет обработку ошибки подключения.

        :param mock_get: Имитация HTTP-запроса.
        :return: None
        :rtype: None
        """
        import requests

        mock_get.side_effect = requests.exceptions.ConnectionError(
            "Нет подключения"
        )

        with self.assertRaises(RuntimeError):
            get_weather(55.7558, 37.6173)

    @patch("api.weather.requests.get")
    def test_missing_weather_data(self, mock_get: Mock) -> None:
        """
        Проверяет обработку ответа без погодных данных.

        :param mock_get: Имитация HTTP-запроса.
        :return: None
        :rtype: None
        """
        mock_response = Mock()
        mock_response.json.return_value = {}
        mock_get.return_value = mock_response

        with self.assertRaises(RuntimeError):
            get_weather(55.7558, 37.6173)



