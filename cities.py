# Список городов с указанием страны и географических координат

CITIES: list[dict[str, str | float]] = [
    {
        "name": "Москва",
        "country": "Россия",
        "latitude": 55.7558,
        "longitude": 37.6173
    },
    {
        "name": "Санкт-Петербург",
        "country": "Россия",
        "latitude": 59.9343,
        "longitude": 30.3351
    },
    {
        "name": "Казань",
        "country": "Россия",
        "latitude": 55.7961,
        "longitude": 49.1064
    },
    {
        "name": "Сочи",
        "country": "Россия",
        "latitude": 43.5855,
        "longitude": 39.7231
    },
    {
        "name": "Екатеринбург",
        "country": "Россия",
        "latitude": 56.8389,
        "longitude": 60.6057
    },
    {
        "name": "Новосибирск",
        "country": "Россия",
        "latitude": 55.0084,
        "longitude": 82.9357
    },
    {
        "name": "Владивосток",
        "country": "Россия",
        "latitude": 43.1155,
        "longitude": 131.8855
    },
    {
        "name": "Калининград",
        "country": "Россия",
        "latitude": 54.7104,
        "longitude": 20.4522
    },
    {
        "name": "Минск",
        "country": "Беларусь",
        "latitude": 53.9006,
        "longitude": 27.5590
    },
    {
        "name": "Алматы",
        "country": "Казахстан",
        "latitude": 43.2389,
        "longitude": 76.8897
    },
    {
        "name": "Астана",
        "country": "Казахстан",
        "latitude": 51.1694,
        "longitude": 71.4491
    },
    {
        "name": "Ташкент",
        "country": "Узбекистан",
        "latitude": 41.2995,
        "longitude": 69.2401
    },
    {
        "name": "Тбилиси",
        "country": "Грузия",
        "latitude": 41.7151,
        "longitude": 44.8271
    },
    {
        "name": "Баку",
        "country": "Азербайджан",
        "latitude": 40.4093,
        "longitude": 49.8671
    },
    {
        "name": "Ереван",
        "country": "Армения",
        "latitude": 40.1792,
        "longitude": 44.4991
    },
    {
        "name": "Стамбул",
        "country": "Турция",
        "latitude": 41.0082,
        "longitude": 28.9784
    },
    {
        "name": "Париж",
        "country": "Франция",
        "latitude": 48.8566,
        "longitude": 2.3522
    },
    {
        "name": "Лондон",
        "country": "Великобритания",
        "latitude": 51.5072,
        "longitude": -0.1276
    },
    {
        "name": "Берлин",
        "country": "Германия",
        "latitude": 52.5200,
        "longitude": 13.4050
    },
    {
        "name": "Токио",
        "country": "Япония",
        "latitude": 35.6762,
        "longitude": 139.6503
    },
    {
        "name": "Нью-Йорк",
        "country": "США",
        "latitude": 40.7128,
        "longitude": -74.0060
    },
    {
        "name": "Дубай",
        "country": "ОАЭ",
        "latitude": 25.2048,
        "longitude": 55.2708
    }
]


def get_city_names() -> list[str]:

    """
    Возвращает список названий всех доступных городов.

    :return: Список названий городов.
    :rtype: list[str]
    """

    return [city["name"] for city in CITIES]


def get_city_by_name(
    city_name: str
) -> dict[str, str | float] | None:

    """
    Находит город по его названию.

    :param city_name: Название города для поиска.
    :return: Информация о городе или None, если город не найден.
    :rtype: dict[str, str | float] | None
    """

    for city in CITIES:
        if city["name"].lower() == city_name.lower():
            return city

    return None


