import requests


def get_weather(latitude: float, longitude: float) -> dict:
    """
    Получает текущую погоду по координатам города.

    :param latitude: Географическая широта города.
    :param longitude: Географическая долгота города.
    :return: Словарь с текущими погодными данными.
    :rtype: dict
    """

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "precipitation,"
            "cloud_cover,"
            "pressure_msl,"
            "wind_speed_10m"
        ),
        "timezone": "auto"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        if "current" not in data:
            raise ValueError("Погодные данные отсутствуют")

        return data["current"]

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Не удалось получить погоду: {error}"
        ) from error

    except ValueError as error:
        raise RuntimeError(
            f"Ошибка обработки погодных данных: {error}"
        ) from error

