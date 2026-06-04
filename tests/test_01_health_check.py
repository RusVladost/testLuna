import pytest
from conftest import assert_valid_json_body


@pytest.mark.smoke
class TestServiceAvailability:

    def test_server_responds_without_5xx(self, api_client, wallet_number):
        response = api_client.get(
            f"/payment-history/v2/persons/{wallet_number}/payments",
            params={"rows": 1}
        )
        assert response.status_code < 500, (
            f"Сервис недоступен! Получен статус {response.status_code}. "
            f"Ожидался код отличный от 500 (200, 401, 403)."
        )
        print(f"Сервер ответил статусом {response.status_code}")

    def test_content_type_is_json(self, api_client, wallet_number):
        response = api_client.get(
            f"/payment-history/v2/persons/{wallet_number}/payments",
            params={"rows": 1}
        )
        content_type = response.headers.get("Content-Type", "")
        assert "application/json" in content_type, (
            f"Content-Type должен быть JSON, получено: '{content_type}'"
        )
        print(f"Content-Type корректен: {content_type}")

    def test_response_body_is_valid_json(self, api_client, wallet_number):

        response = api_client.get(
            f"/payment-history/v2/persons/{wallet_number}/payments",
            params={"rows": 1}
        )

        try:
            body = assert_valid_json_body(response, test_name="helth_check")

            assert isinstance(body, dict), (
                f"Тело ответа должно быть JSON-объектом, получен {type(body).__name__}"
            )
            print(f"Тело ответа - валидный JSON")
        except ValueError as e:
            pytest.fail(f"Тело ответа не является JSON: {e}")

    def test_error_response_structure(self, api_client, wallet_number):
        response = api_client.get(
            f"/payment-history/v2/persons/{wallet_number}/payments",
            params={"rows": 1}
        )
        if response.status_code not in [200, 201]:
            body = assert_valid_json_body(response, test_name="helth_check")
            assert "serviceName" in body, (
                "Ответ ошибки должен содержать поле 'serviceName'"
            )
            assert "errorCode" in body, (
                "Ответ ошибки должен содержать поле 'errorCode'"
            )
            assert "userMessage" in body, (
                "Ответ ошибки должен содержать поле 'userMessage'"
            )

            print(f"Структура ошибки корректна: "
                  f"serviceName={body['serviceName']}, "
                  f"errorCode={body['errorCode']}")

        elif response.status_code == 200:
            print("Получен успешный ответ (200), структура ошибки не проверяется")

    def test_success_response_structure(self, api_client, wallet_number):
        response = api_client.get(
            f"/payment-history/v2/persons/{wallet_number}/payments",
            params={"rows": 10}
        )

        if response.status_code == 200:
            body = assert_valid_json_body(response, test_name="helth_check")

            # Проверяем корневые поля
            assert "data" in body, "Ответ должен содержать поле 'data'"
            assert isinstance(body["data"], list), "Поле 'data' должно быть массивом"
            assert len(body["data"]) > 0, "Массив 'data' не должен быть пустым (запросили rows=10)"
            assert "nextTxnId" in body, "Ответ должен содержать поле 'nextTxnId'"

            # Проверяем структуру первого платежа
            first_payment = body["data"][0]
            required_fields = ["txnId", "status", "type", "sum", "commission", "total"]

            for field in required_fields:
                assert field in first_payment, (
                    f"Платёж должен содержать поле '{field}'"
                )

            # Проверяем типы данных
            assert isinstance(first_payment["txnId"], int), "txnId должен быть числом"
            assert isinstance(first_payment["status"], str), "status должен быть строкой"
            assert isinstance(first_payment["sum"], dict), "sum должен быть объектом"
            assert isinstance(first_payment["sum"]["amount"], (int, float)), \
                "sum.amount должен быть числом"
            assert first_payment["sum"]["currency"] == 643, \
                "sum.currency должен быть 643 (RUB)"

            print(f"Структура успешного ответа корректна. "
                  f"Найдено платежей: {len(body['data'])}")

        elif response.status_code != 200:
            # С фейковым токеном это нормально
            print(f"Получен статус {response.status_code}, "
                  f"структура успешного ответа не проверяется")