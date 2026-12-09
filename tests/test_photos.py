import unittest
from unittest.mock import patch, Mock

import requests

from api.photos import (
    search_city_photos,
    extract_photo_links,
    download_photo
)


class TestPhotos(unittest.TestCase):
    """Тесты для работы с фотографиями."""

    def test_extract_photo_links(self) -> None:
        """
        Проверяет извлечение ссылок из XML.

        :return: None
        :rtype: None
        """
        xml_data = """
        <root>
            <image-link>https://example.com/photo1.jpg</image-link>
            <image-link>https://example.com/photo2.jpg</image-link>
        </root>
        """

        result = extract_photo_links(xml_data)

        self.assertEqual(len(result), 2)
        self.assertIn("https://example.com/photo1.jpg", result)

    def test_extract_empty_links(self) -> None:
        """
        Проверяет XML без ссылок на фотографии.

        :return: None
        :rtype: None
        """
        xml_data = "<root></root>"

        result = extract_photo_links(xml_data)

        self.assertEqual(result, [])

    def test_invalid_xml(self) -> None:
        """
        Проверяет обработку некорректного XML.

        :return: None
        :rtype: None
        """
        with self.assertRaises(ValueError):
            extract_photo_links("<root>")

    @patch("api.photos.requests.post")
    def test_search_without_api_key(self, mock_post: Mock) -> None:
        """
        Проверяет обработку отсутствующего ключа Яндекса.

        :param mock_post: Имитация HTTP-запроса.
        :return: None
        :rtype: None
        """
        with patch("api.photos.YANDEX_API_KEY", ""):
            with self.assertRaises(RuntimeError):
                search_city_photos("Москва")

        mock_post.assert_not_called()

    @patch("api.photos.requests.post")
    def test_search_success(self, mock_post: Mock) -> None:
        """
        Проверяет успешный ответ поискового API.

        :param mock_post: Имитация HTTP-запроса.
        :return: None
        :rtype: None
        """
        import base64

        xml_data = (
            "<root><image-link>"
            "https://example.com/photo.jpg"
            "</image-link></root>"
        )

        mock_response = Mock()
        mock_response.json.return_value = {
            "rawData": base64.b64encode(
                xml_data.encode("utf-8")
            ).decode("utf-8")
        }
        mock_post.return_value = mock_response

        with patch("api.photos.YANDEX_API_KEY", "test_key"):
            with patch("api.photos.YANDEX_FOLDER_ID", "test_folder"):
                result = search_city_photos("Москва")

        self.assertIn("photo.jpg", result)

    @patch("api.photos.requests.get")
    def test_download_connection_error(
        self,
        mock_get: Mock
    ) -> None:
        """
        Проверяет обработку ошибки при скачивании.

        :param mock_get: Имитация HTTP-запроса.
        :return: None
        :rtype: None
        """
        mock_get.side_effect = requests.exceptions.ConnectionError(
            "Нет подключения"
        )

        with self.assertRaises(RuntimeError):
            download_photo(
                "https://example.com/photo.jpg",
                "test_photo.jpg"
            )



