import os
from dotenv import load_dotenv


load_dotenv()

GNEWS_API_KEY: str = os.getenv("GNEWS_API_KEY", "")
YANDEX_API_KEY: str = os.getenv("YANDEX_API_KEY", "")
YANDEX_FOLDER_ID: str = os.getenv("YANDEX_FOLDER_ID", "")



