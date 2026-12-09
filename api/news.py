import requests
from config import GNEWS_API_KEY


def get_city_news(city_name: str) -> list[dict[str, str]]:
    """
    Получает новости об указанном городе.

    :param city_name: Название города для поиска новостей.
    :return: Список словарей с информацией о новостях.
    :rtype: list[dict[str, str]]
    """

    if not GNEWS_API_KEY:
        raise RuntimeError("Не указан API-ключ GNews")

    if not city_name.strip():
        raise ValueError("Название города не может быть пустым")

    url = "https://gnews.io/api/v4/search"

    headers = {
        "X-Api-Key": GNEWS_API_KEY
    }

    params = {
        "q": city_name,
        "lang": "ru",
        "max": 5,
        "sortby": "publishedAt"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Некорректный ответ сервера")

        articles = data.get("articles", [])

        news_list = []

        for article in articles:
            if not isinstance(article, dict):
                continue

            source = article.get("source", {})

            if not isinstance(source, dict):
                source = {}

            news = {
                "title": article.get("title") or "Без заголовка",
                "description": article.get("description") or "Описание отсутствует",
                "url": article.get("url") or "",
                "image": article.get("image") or "",
                "publishedAt": article.get("publishedAt") or "",
                "source": source.get("name") or "Неизвестный источник"
            }

            news_list.append(news)

        return news_list

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Не удалось получить новости: {error}"
        ) from error

    except ValueError as error:
        raise RuntimeError(
            f"Ошибка обработки новостей: {error}"
        ) from error


