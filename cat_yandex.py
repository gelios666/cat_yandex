import requests
import json
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def create_folder(token: str, folder_name: str) -> None:
    """
    Создаёт папку на Яндекс.Диске.
    """
    url = "https://cloud-api.yandex.net/v1/disk/resources"
    headers = {"Authorization": f"OAuth {token}"}
    params = {"path": folder_name}
    response = requests.put(url, headers=headers, params=params)

    if response.status_code == 201:
        logging.info("Папка %s успешно создана", folder_name)
    elif response.status_code == 409:
        logging.info("Папка %s уже существует", folder_name)
    else:
        logging.error("Ошибка при создании папки: %s", response.json())


def upload_to_yandex(token: str, file_content: bytes, disk_file: str) -> bool:
    """
    Загружает файл на Яндекс.Диск "по воздуху".
    """
    upload_url = "https://cloud-api.yandex.net/v1/disk/resources/upload"
    headers = {"Authorization": f"OAuth {token}"}
    params = {"path": disk_file, "overwrite": "true"}

    response = requests.get(upload_url, headers=headers, params=params)
    if response.status_code != 200:
        logging.error("Ошибка при получении ссылки: %s", response.json())
        return False

    upload_href = response.json().get("href")
    if not upload_href:
        logging.error("Отсутствует ссылка для загрузки")
        return False

    upload_response = requests.put(upload_href, data=file_content)
    if upload_response.status_code == 201:
        logging.info("Файл %s успешно загружен на Яндекс.Диск", disk_file)
        return True

    logging.error("Ошибка при загрузке: %s", upload_response.json())
    return False


def main():
    """
    Основная логика программы.
    """
    text_input = input("Введите текст для картинки на английском: ")
    token = input("Введите токен от Яндекс.Диска: ")

    # Формируем URL
    url = f"https://cataas.com/cat/says/{text_input}?size=50&color=white&json=true"
    response = requests.get(url)
    if response.status_code != 200:
        logging.error("Ошибка при получении информации о картинке")
        return

    data = response.json()
    image_url = data['url']

    # Скачиваем картинку в память
    image_response = requests.get(image_url)
    if image_response.status_code != 200:
        logging.error("Не удалось скачать картинку")
        return

    file_content = image_response.content
    filename = f"{text_input}.jpg"
    group_name = "pd_fpy_134"
    disk_path = f"{group_name}/{filename}"

    # Создаём папку
    create_folder(token, group_name)

    # Загружаем на Диск
    if upload_to_yandex(token, file_content, disk_path):
        # Сохраняем JSON с информацией
        result = {
            "filename": filename,
            "size": len(file_content),
            "disk_path": disk_path
        }
        with open("result.json", "w") as f:
            json.dump(result, f, indent=4)
        logging.info("Информация сохранена в result.json")


if __name__ == "__main__":
    main()
