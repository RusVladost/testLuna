import pytest
from conftest import assert_valid_json_body



@pytest.mark.payment
class TestPaymentExecution:
    # Допустимые статусы платежа согласно документации
    VALID_STATUSES = ["WAITING", "PROCESSING", "SUCCESS", "ERROR", "REJECTED"]

    @pytest.fixture
    def payment_id(self):
        from tests.test_03_create_payment import TestCreatePayment

        payment_id = TestCreatePayment.created_payment_id
        if payment_id:
            print(f"Используем ID из теста 3: {payment_id}")
        else:
            payment_id = "test-default-id-0000"
            print(f"Тест 3 не запускался, используем дефолтный ID: {payment_id}")
        return payment_id

    def test_status_endpoint_accessible(self, api_client, payment_id):

        response = api_client.get(
            f"/sinap/api/v2/terms/99/payments/{payment_id}"
        )

        assert response.status_code < 500, (
            f"Сервис недоступен! Статус: {response.status_code}"
        )
        print(f"Эндпоинт ответил статусом {response.status_code}")

    def test_content_type_is_json(self, api_client, payment_id):
        """
        Тест 4.2: Content-Type должен быть JSON.
        """
        response = api_client.get(
            f"/sinap/api/v2/terms/99/payments/{payment_id}"
        )

        content_type = response.headers.get("Content-Type", "")
        assert "application/json" in content_type, (
            f"Content-Type должен быть JSON, получен: '{content_type}'"
        )
        print(f"Content-Type: {content_type}")

    def test_success_response_structure(self, api_client, payment_id):

        response = api_client.get(
            f"/sinap/api/v2/terms/99/payments/{payment_id}"
        )

        if response.status_code == 200:
            body = assert_valid_json_body(response, test_name="payment_execution")

            # Обязательные поля верхнего уровня
            required_fields = ["id", "status", "sum", "paymentMethod", "fields"]
            for field in required_fields:
                assert field in body, (
                    f"Ответ должен содержать поле '{field}'"
                )

            print(f"Все обязательные поля присутствуют: {', '.join(required_fields)}")

        elif response.status_code != 200:
            print(f"Платёж {payment_id} не найден")

    def test_status_is_valid(self, api_client, payment_id):
        response = api_client.get(
            f"/sinap/api/v2/terms/99/payments/{payment_id}"
        )

        if response.status_code == 200:
            body = assert_valid_json_body(response, test_name="payment_execution")

            assert body["status"] in self.VALID_STATUSES, (
                f"Неизвестный статус: '{body['status']}'. "
                f"Допустимые: {self.VALID_STATUSES}"
            )
            print(f"Статус платежа: {body['status']} (допустимый)")
        elif response.status_code not in [200, 202]:
            print(f"Статус {response.status_code} - проверка статуса платежа невозможна")

    def test_payment_amount_is_correct(self, api_client, payment_id):

        response = api_client.get(
            f"/sinap/api/v2/terms/99/payments/{payment_id}"
        )

        if response.status_code == 200:
            body = assert_valid_json_body(response, test_name="payment_execution")

            assert body["sum"]["amount"] == 1.00, (
                f"Сумма должна быть 1.00, получена: {body['sum']['amount']}"
            )
            assert body["sum"]["currency"] == 643, (
                f"Валюта должна быть 643, получена: {body['sum']['currency']}"
            )
            print(f"Сумма корректна: {body['sum']['amount']} RUB")
        elif response.status_code not in [200, 202]:
            print(f"Статус {response.status_code} - проверка суммы и валюты платежа невозможна")

    def test_response_id_matches_request(self, api_client, payment_id):

        response = api_client.get(
            f"/sinap/api/v2/terms/99/payments/{payment_id}"
        )

        if response.status_code == 200:
            body = assert_valid_json_body(response, test_name="payment_execution")

            assert body["id"] == payment_id, (
                f"ID не совпадает: запрошен {payment_id}, получен {body['id']}"
            )
            print(f"ID совпадает: {body['id']}")
        elif response.status_code not in [200, 202]:
            print(f"Статус {response.status_code} - проверка id платежа невозможна")

    def test_error_response_structure(self, api_client, payment_id):

        response = api_client.get(
            f"/sinap/api/v2/terms/99/payments/{payment_id}"
        )

        if response.status_code not in [200, 202]:
            body = assert_valid_json_body(response, test_name="payment_execution")

            assert "errorCode" in body, "Ответ ошибки должен содержать errorCode"
            print(f"Код ошибки: {body.get('errorCode')}")