import customtkinter as ctk
import threading

from PIL import Image

from cities import get_city_names, get_city_by_name
from api.weather import get_weather
from api.photos import (
    search_city_photos,
    extract_photo_links,
    download_photo
)
from api.news import get_city_news


# Настройки приложения
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# Цветовая палитра
BACKGROUND = "#171B24"
CARD_COLOR = "#222936"
CARD_LIGHT = "#2B3545"
ACCENT = "#3985E8"
TEXT_COLOR = "#FFFFFF"
SECONDARY_TEXT = "#AAB5C5"


# Глобальные переменные
window = None
city_menu = None
show_button = None

weather_label = None
photo_label = None
news_textbox = None
status_label = None

city_photo = None
pending_tasks = 0


def load_weather(latitude: float, longitude: float) -> None:
    """
    Загружает погодные данные в отдельном потоке.

    :param latitude: Географическая широта города.
    :param longitude: Географическая долгота города.
    :return: None
    :rtype: None
    """
    try:
        weather = get_weather(latitude, longitude)

        result = (
            f"Температура\n"
            f"{weather['temperature_2m']} °C\n\n"
            f"Ощущается как: {weather['apparent_temperature']} °C\n"
            f"Влажность: {weather['relative_humidity_2m']} %\n"
            f"Осадки: {weather['precipitation']} мм\n"
            f"Облачность: {weather['cloud_cover']} %\n"
            f"Давление: {weather['pressure_msl']} гПа\n"
            f"Ветер: {weather['wind_speed_10m']} км/ч"
        )

    except (RuntimeError, KeyError) as error:
        result = f"Не удалось загрузить погоду:\n{error}"

    window.after(0, update_weather, result)


def update_weather(result: str) -> None:
    """
    Отображает полученные погодные данные.

    :param result: Текст с погодой или ошибкой.
    :return: None
    :rtype: None
    """
    weather_label.configure(text=result)
    finish_task()


def load_photo(city_name: str) -> None:
    """
    Ищет и скачивает фотографию выбранного города.

    :param city_name: Название города.
    :return: None
    :rtype: None
    """
    try:
        xml_data = search_city_photos(city_name)
        photo_links = extract_photo_links(xml_data)

        if not photo_links:
            raise RuntimeError("Фотографии не найдены")

        photo_path = None
        last_error = ""

        # Пробуем ссылки по очереди
        for index, photo_url in enumerate(photo_links):
            try:
                file_name = (
                    city_name.replace(" ", "_")
                    + f"_{index + 1}.jpg"
                )

                candidate_path = download_photo(
                    photo_url,
                    file_name
                )

                with Image.open(candidate_path) as image:
                    image.verify()

                photo_path = candidate_path
                break

            except (RuntimeError, OSError, ValueError) as error:
                last_error = str(error)

        if photo_path is None:
            raise RuntimeError(
                f"Не удалось скачать фотографию. {last_error}"
            )

        result = (True, photo_path)

    except (RuntimeError, ValueError, OSError) as error:
        result = (False, str(error))

    window.after(0, update_photo, result)


def update_photo(result: tuple[bool, str]) -> None:
    """
    Показывает загруженную фотографию.

    :param result: Результат загрузки фотографии.
    :return: None
    :rtype: None
    """
    global city_photo

    success, value = result

    if success:
        try:
            with Image.open(value) as source_image:
                image = source_image.copy()

            image.thumbnail((480, 280))

            city_photo = ctk.CTkImage(
                light_image=image,
                dark_image=image,
                size=(480, 280)
            )

            photo_label.configure(
                image=city_photo,
                text=""
            )

        except OSError as error:
            photo_label.configure(
                image=None,
                text=f"Ошибка открытия фотографии:\n{error}"
            )
    else:
        photo_label.configure(
            image=None,
            text=f"Фотография недоступна:\n{value}"
        )

    finish_task()


def load_news(city_name: str) -> None:
    """
    Загружает новости выбранного города.

    :param city_name: Название города.
    :return: None
    :rtype: None
    """
    try:
        articles = get_city_news(city_name)

        if not articles:
            result = "По этому городу новостей пока нет."
        else:
            result = ""

            for index, article in enumerate(articles, start=1):
                result += (
                    f"{index}. {article['title']}\n\n"
                    f"{article['description']}\n\n"
                    f"Источник: {article['source']}\n"
                    f"Дата: {article['publishedAt']}\n"
                    f"Ссылка: {article['url']}\n\n"
                    f"{'-' * 45}\n\n"
                )

    except (RuntimeError, ValueError, KeyError) as error:
        result = f"Не удалось загрузить новости:\n{error}"

    window.after(0, update_news, result)


def update_news(result: str) -> None:
    """
    Отображает полученные новости.

    :param result: Текст с новостями.
    :return: None
    :rtype: None
    """
    news_textbox.configure(state="normal")
    news_textbox.delete("1.0", "end")
    news_textbox.insert("1.0", result)
    news_textbox.configure(state="disabled")

    finish_task()


def finish_task() -> None:
    """
    Учитывает завершение фоновой задачи.

    :return: None
    :rtype: None
    """
    global pending_tasks

    pending_tasks -= 1

    if pending_tasks == 0:
        show_button.configure(
            state="normal",
            text="Обновить"
        )
        status_label.configure(
            text="Данные обновлены",
            text_color="#65C98B"
        )


def show_city() -> None:
    """
    Запускает загрузку информации о выбранном городе.

    :return: None
    :rtype: None
    """
    global pending_tasks, city_photo

    city_name = city_menu.get()
    city_info = get_city_by_name(city_name)

    if city_info is None:
        status_label.configure(
            text="Город не найден",
            text_color="#F07878"
        )
        return

    show_button.configure(
        state="disabled",
        text="Загрузка..."
    )

    status_label.configure(
        text="Загружаем данные...",
        text_color=SECONDARY_TEXT
    )

    pending_tasks = 3
    city_photo = None

    weather_label.configure(text="Загружаем погоду...")

    photo_label.configure(
        image=None,
        text="Загружаем фотографию..."
    )

    news_textbox.configure(state="normal")
    news_textbox.delete("1.0", "end")
    news_textbox.insert("1.0", "Загружаем новости...")
    news_textbox.configure(state="disabled")

    # Загрузка погоды
    threading.Thread(
        target=load_weather,
        args=(
            float(city_info["latitude"]),
            float(city_info["longitude"])
        ),
        daemon=True
    ).start()

    # Загрузка фотографии
    threading.Thread(
        target=load_photo,
        args=(city_name,),
        daemon=True
    ).start()

    # Загрузка новостей
    threading.Thread(
        target=load_news,
        args=(city_name,),
        daemon=True
    ).start()


def create_interface() -> None:
    """
    Создаёт главное окно приложения CityPulse.

    :return: None
    :rtype: None
    """
    global window, city_menu, show_button
    global weather_label, photo_label
    global news_textbox, status_label

    # Главное окно
    window = ctk.CTk()
    window.title("Города мира")
    window.geometry("1050x850")
    window.minsize(850, 700)
    window.configure(fg_color=BACKGROUND)

    # Верхняя часть
    header = ctk.CTkFrame(
        window,
        fg_color="transparent"
    )
    header.pack(fill="x", padx=30, pady=(20, 10))

    title_label = ctk.CTkLabel(
        header,
        text="АГРЕГАТОР ПОГОДЫ И НОВОСТЕЙ",
        font=("Arial", 34, "bold"),
        text_color=TEXT_COLOR
    )
    title_label.pack(side="left")

    subtitle_label = ctk.CTkLabel(
        header,
        text="ПОГОДА  ФОТОГРАФИИ И НОВОСТИ",
        font=("Arial", 11, "bold"),
        text_color=SECONDARY_TEXT
    )
    subtitle_label.pack(side="right", pady=15)

    # Панель выбора города
    control_frame = ctk.CTkFrame(
        window,
        fg_color=CARD_COLOR,
        corner_radius=15
    )
    control_frame.pack(
        fill="x",
        padx=30,
        pady=10
    )

    city_menu = ctk.CTkOptionMenu(
        control_frame,
        values=get_city_names(),
        width=280,
        height=42,
        font=("Arial", 14),
        corner_radius=10
    )
    city_menu.pack(
        side="left",
        padx=15,
        pady=15
    )

    show_button = ctk.CTkButton(
        control_frame,
        text="Обновить",
        command=show_city,
        width=150,
        height=42,
        corner_radius=10,
        font=("Arial", 14, "bold")
    )
    show_button.pack(
        side="left",
        padx=5,
        pady=15
    )

    status_label = ctk.CTkLabel(
        control_frame,
        text="Выберите город",
        text_color=SECONDARY_TEXT,
        font=("Arial", 12)
    )
    status_label.pack(
        side="right",
        padx=20
    )

    # Основная область
    main_frame = ctk.CTkFrame(
        window,
        fg_color="transparent"
    )
    main_frame.pack(
        fill="both",
        expand=True,
        padx=30,
        pady=10
    )

    main_frame.grid_columnconfigure(0, weight=1)
    main_frame.grid_columnconfigure(1, weight=2)
    main_frame.grid_rowconfigure(1, weight=1)

    # Карточка погоды
    weather_card = ctk.CTkFrame(
        main_frame,
        fg_color=CARD_COLOR,
        corner_radius=18
    )
    weather_card.grid(
        row=0,
        column=0,
        sticky="nsew",
        padx=(0, 10),
        pady=5
    )

    weather_heading = ctk.CTkLabel(
        weather_card,
        text="ТЕКУЩАЯ ПОГОДА",
        font=("Arial", 15, "bold"),
        text_color=SECONDARY_TEXT
    )
    weather_heading.pack(
        anchor="w",
        padx=20,
        pady=(20, 10)
    )

    weather_label = ctk.CTkLabel(
        weather_card,
        text="Выберите город\nи нажмите «Обновить»",
        font=("Arial", 15),
        text_color=TEXT_COLOR,
        justify="left",
        anchor="w"
    )
    weather_label.pack(
        anchor="w",
        padx=20,
        pady=15
    )

    # Карточка фотографии
    photo_card = ctk.CTkFrame(
        main_frame,
        fg_color=CARD_COLOR,
        corner_radius=18
    )
    photo_card.grid(
        row=0,
        column=1,
        sticky="nsew",
        padx=(10, 0),
        pady=5
    )

    photo_heading = ctk.CTkLabel(
        photo_card,
        text="ФОТОГРАФИЯ ГОРОДА",
        font=("Arial", 15, "bold"),
        text_color=SECONDARY_TEXT
    )
    photo_heading.pack(
        anchor="w",
        padx=20,
        pady=(20, 10)
    )

    photo_label = ctk.CTkLabel(
        photo_card,
        text="Здесь появится фотография города",
        font=("Arial", 14),
        text_color=SECONDARY_TEXT
    )
    photo_label.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=10
    )

    # Карточка новостей
    news_card = ctk.CTkFrame(
        main_frame,
        fg_color=CARD_COLOR,
        corner_radius=18
    )
    news_card.grid(
        row=1,
        column=0,
        columnspan=2,
        sticky="nsew",
        pady=(15, 5)
    )

    news_heading = ctk.CTkLabel(
        news_card,
        text="ПОСЛЕДНИЕ НОВОСТИ",
        font=("Arial", 16, "bold"),
        text_color=SECONDARY_TEXT
    )
    news_heading.pack(
        anchor="w",
        padx=20,
        pady=(15, 5)
    )

    # Увеличенный шрифт новостей
    news_textbox = ctk.CTkTextbox(
        news_card,
        font=("Arial", 16),
        wrap="word",
        fg_color=CARD_LIGHT,
        corner_radius=12,
        border_width=0
    )
    news_textbox.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=(5, 15)
    )

    news_textbox.insert(
        "1.0",
        "Здесь появятся последние новости выбранного города."
    )
    news_textbox.configure(state="disabled")

    # Нижняя подпись
    footer_label = ctk.CTkLabel(
        window,
        text="ALINA GALINA",
        font=("Arial", 11),
        text_color=SECONDARY_TEXT
    )
    footer_label.pack(pady=10)

    # Запускаем главное окно
    window.mainloop()



