import unittest
from unittest.mock import patch, Mock

import requests

from api.news import get_city_news


class TestNews(unittest.TestCase):
    """Тесты для получения новостей."""

    @patch("api.news.requests.get")
    def test_get_news_success(self, mock_get: Mock) -> None:
        """
        Проверяет успешное получение новостей.

        :param mock_get: Имитация HTTP-запроса.
        :return: None
        :rtype: None
        """
        mock_response = Mock()
        mock_response.json.return_value = {
            "articles": [
                {
                    "title": "Новости Москвы",
                    "description": "Описание новости",
                    "url": "https://example.com",
                    "image": "",
                    "publishedAt": "2026-12-09T10:00:00Z",
                    "source": {"name": "Тестовый источник"}
                }
            ]
        }
        mock_get.return_value = mock_response

        with patch("api.news.GNEWS_API_KEY", "test_key"):
            result = get_city_news("Москва")

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["title"], "Новости Москвы")
        self.assertEqual(result[0]["source"], "Тестовый источник")

    @patch("api.news.requests.get")
    def test_city_name_is_passed(self, mock_get: Mock) -> None:
        """
        Проверяет передачу названия города в запрос.

        :param mock_get: Имитация HTTP-запроса.
        :return: None
        :rtype: None
        """
        mock_response = Mock()
        mock_response.json.return_value = {"articles": []}
        mock_get.return_value = mock_response

        with patch("api.news.GNEWS_API_KEY", "test_key"):
            get_city_news("Казань")

        request_params = mock_get.call_args.kwargs["params"]

        self.assertEqual(request_params["q"], "Казань")

    def test_empty_city_name(self) -> None:
        """
        Проверяет обработку пустого названия города.

        :return: None
        :rtype: None
        """
        with patch("api.news.GNEWS_API_KEY", "test_key"):
            with self.assertRaises(ValueError):
                get_city_news("   ")

    def test_missing_api_key(self) -> None:
        """
        Проверяет обработку отсутствующего API-ключа.

        :return: None
        :rtype: None
        """
        with patch("api.news.GNEWS_API_KEY", ""):
            with self.assertRaises(RuntimeError):
                get_city_news("Москва")

    @patch("api.news.requests.get")
    def test_connection_error(self, mock_get: Mock) -> None:
        """
        Проверяет обработку ошибки подключения.

        :param mock_get: Имитация HTTP-запроса.
        :return: None
        :rtype: None
        """
        mock_get.side_effect = requests.exceptions.ConnectionError(
            "Нет подключения"
        )

        with patch("api.news.GNEWS_API_KEY", "test_key"):
            with self.assertRaises(RuntimeError):
                get_city_news("Москва")

    @patch("api.news.requests.get")
    def test_empty_news_list(self, mock_get: Mock) -> None:
        """
        Проверяет корректную обработку пустого списка новостей.

        :param mock_get: Имитация HTTP-запроса.
        :return: None
        :rtype: None
        """
        mock_response = Mock()
        mock_response.json.return_value = {"articles": []}
        mock_get.return_value = mock_response

        with patch("api.news.GNEWS_API_KEY", "test_key"):
            result = get_city_news("Москва")

        self.assertEqual(result, [])



