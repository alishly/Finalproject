import base64
import requests
import xml.etree.ElementTree as ET

from pathlib import Path
from config import YANDEX_API_KEY, YANDEX_FOLDER_ID


def search_city_photos(city_name: str) -> str:
    """
    Выполняет поиск фотографий указанного города.

    :param city_name: Название города для поиска.
    :return: XML-ответ с результатами поиска.
    :rtype: str
    """

    if not YANDEX_API_KEY or not YANDEX_FOLDER_ID:
        raise RuntimeError(
            "Не настроены ключ или ID каталога Яндекса"
        )

    url = "https://searchapi.api.cloud.yandex.net/v2/image/search"

    headers = {
        "Authorization": f"Api-Key {YANDEX_API_KEY}",
        "Content-Type": "application/json"
    }

    params = {
        "query": {
            "searchType": "SEARCH_TYPE_RU",
            "queryText": f"{city_name} панорама города",
            "familyMode": "FAMILY_MODE_STRICT",
            "page": "0",
            "fixTypoMode": "FIX_TYPO_MODE_OFF"
        },
        "imageSpec": {
            "format": "IMAGE_FORMAT_JPEG",
            "size": "IMAGE_SIZE_LARGE",
            "orientation": "IMAGE_ORIENTATION_HORIZONTAL"
        },
        "docsOnPage": "5",
        "folderId": YANDEX_FOLDER_ID
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=params,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

        if "rawData" not in data:
            raise ValueError(
                "В ответе Яндекса отсутствуют результаты поиска"
            )

        xml_data = base64.b64decode(
            data["rawData"]
        ).decode("utf-8")

        return xml_data

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Ошибка подключения к Яндексу: {error}"
        ) from error

    except (ValueError, KeyError) as error:
        raise RuntimeError(
            f"Ошибка обработки результатов поиска: {error}"
        ) from error


def extract_photo_links(xml_data: str) -> list[str]:
    """
    Извлекает ссылки на фотографии из XML-ответа Яндекса.

    :param xml_data: XML-ответ поискового API.
    :return: Список ссылок на найденные фотографии.
    :rtype: list[str]
    """

    try:
        root = ET.fromstring(xml_data)

        photo_links = []

        for image in root.findall(".//image-link"):
            if image.text:
                photo_links.append(image.text.strip())

        return photo_links

    except ET.ParseError as error:
        raise ValueError(
            f"Не удалось прочитать XML: {error}"
        ) from error


def download_photo(photo_url: str, file_name: str) -> str:
    """
    Скачивает фотографию и сохраняет её в папку images.

    :param photo_url: Ссылка на фотографию.
    :param file_name: Имя сохраняемого файла.
    :return: Путь к сохранённой фотографии.
    :rtype: str
    """

    images_folder = (
        Path(__file__).resolve().parent.parent / "images"
    )

    images_folder.mkdir(exist_ok=True)

    file_path = images_folder / file_name

    try:
        response = requests.get(
            photo_url,
            timeout=20
        )

        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")

        if not content_type.startswith("image/"):
            raise ValueError(
                "По ссылке получен не файл изображения"
            )

        file_path.write_bytes(response.content)

        return str(file_path)

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Не удалось скачать фотографию: {error}"
        ) from error


