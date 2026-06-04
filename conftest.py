"""
Общие фикстуры и конфигурация для всех тестов.
"""
import pytest
import os
from dotenv import load_dotenv
from requests import Response

# Загружаем переменные окружения из .env файла (если есть)
load_dotenv()


@pytest.fixture(scope="session")
def base_url():
    return os.getenv("QIWI_BASE_URL", "https://edge.qiwi.com")


@pytest.fixture(scope="session")
def auth_token():
    return os.getenv("QIWI_TOKEN", "Bearer fake_token_for_contract_testing")


@pytest.fixture(scope="session")
def wallet_number():
    return os.getenv("QIWI_WALLET", "79112223344")


@pytest.fixture(scope="session")
def api_client(base_url, auth_token):
    from utils.api_client import ApiClient
    return ApiClient(base_url, auth_token)


def pytest_configure(config):
    config.addinivalue_line("markers", "smoke: smoke-тесты доступности сервиса")
    config.addinivalue_line("markers", "balance: тесты проверки баланса")
    config.addinivalue_line("markers", "payment: тесты платёжного цикла")


def assert_valid_json_body(response: Response, test_name=""):

    prefix = f"[{test_name}] " if test_name else ""

    # 1. Не пустое
    assert response.text and len(response.text.strip()) > 0, (
        f"{prefix}Тело ответа пустое (статус {response.status_code})"
    )

    # 2. Валидный JSON
    try:
        body = response.json()
    except ValueError as e:
        raise AssertionError(
            f"{prefix}Тело ответа не является валидным JSON "
            f"(статус {response.status_code}).\n"
            f"Ошибка парсинга: {e}\n"
            f"Получено: {response.text[:200]}"
        )

    # 3. Объект (dict), ни массив, ни строка, не null
    assert isinstance(body, dict), (
        f"{prefix}Тело ответа должно быть JSON-объектом, "
        f"получен тип: {type(body).__name__}"
    )

    return body