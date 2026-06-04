
import pytest
from test_data.payloads import get_payment_payload, generate_payment_id
from conftest import assert_valid_json_body



@pytest.mark.payment
class TestCreatePayment:
    # Сохраняем ID созданного платежа для следующего теста
    created_payment_id = None

    @pytest.fixture
    def payment_payload(self):
        """тело запроса на создание платежа 1.00 RUB"""
        payment_id = generate_payment_id()
        return get_payment_payload(payment_id=payment_id, amount=1.00)

    def test_create_payment_endpoint_accessible(self, api_client, payment_payload):
        
        response = api_client.post(
            "/sinap/api/v2/terms/99/payments",
            data=payment_payload
        )

        assert response.status_code < 500, (
            f"Сервис недоступен! Статус: {response.status_code}"
        )

        assert response.status_code != 404, (
            "Эндпоинт не найден (404) - проверьте URL"
        )
        print(f"Эндпоинт ответил статусом {response.status_code}")

    def test_content_type_is_json(self, api_client, payment_payload):

        response = api_client.post(
            "/sinap/api/v2/terms/99/payments",
            data=payment_payload
        )

        content_type = response.headers.get("Content-Type", "")
        assert "application/json" in content_type, (
            f"Content-Type должен быть JSON, получен: '{content_type}'"
        )
        print(f"Content-Type: {content_type}")

    def test_request_body_is_correct(self, payment_payload):
        """самопроверка отправялемого body"""
        assert payment_payload["sum"]["amount"] == 1.00, (
            f"Сумма должна быть 1.00, получена: {payment_payload['sum']['amount']}"
        )
        assert payment_payload["sum"]["currency"] == "643", (
            f"Валюта должна быть 643 (RUB), получена: {payment_payload['sum']['currency']}"
        )
        assert payment_payload["paymentMethod"]["type"] == "Account", (
            f"Тип платежа должен быть Account, получен: {payment_payload['paymentMethod']['type']}"
        )
        assert "id" in payment_payload, "В запросе должен быть id"
        print(f"Тело запроса корректно: сумма={payment_payload['sum']['amount']} RUB, "
              f"id={payment_payload['id']}")

    def test_success_response_has_correct_status(self, api_client, payment_payload):
        """
        При успехе статус должен быть WAITING.
        """
        response = api_client.post(
            "/sinap/api/v2/terms/99/payments",
            data=payment_payload
        )

        if response.status_code in [200, 202]:
            body = assert_valid_json_body(response, test_name="create_payment")

            assert "status" in body, "Ответ должен содержать поле 'status'"
            assert body["status"] == "WAITING", (
                f"Новый платёж должен быть в статусе WAITING, получен: {body['status']}"
            )
            print(f"Статус платежа: {body['status']}")

        elif response.status_code not in [200, 202]:
            print(f"Статус {response.status_code} - проверка статуса невозможна")

    def test_response_id_matches_sent_id(self, api_client, payment_payload):
        """
        ID в ответе должен совпадать с отправленным.
        """
        sent_id = payment_payload["id"]
        response = api_client.post(
            "/sinap/api/v2/terms/99/payments",
            data=payment_payload
        )

        if response.status_code in [200, 202]:
            body = assert_valid_json_body(response, test_name="create_payment")

            assert "id" in body, "Ответ должен содержать id"
            assert body["id"] == sent_id, (
                f"ID не совпадает: отправлен {sent_id}, получен {body['id']}"
            )
            print(f"ID совпадает: {body['id']}")
        elif response.status_code not in [200, 202]:
            print(f"Статус {response.status_code} - проверка id невозможна")

    def test_response_contains_sum(self, api_client, payment_payload):
        """
        Ответ должен содержать сумму платежа.
        """
        response = api_client.post(
            "/sinap/api/v2/terms/99/payments",
            data=payment_payload
        )

        if response.status_code in [200, 202]:
            body = assert_valid_json_body(response, test_name="create_payment")

            assert "sum" in body, "Ответ должен содержать поле 'sum'"
            assert body["sum"]["amount"] == 1.00, (
                f"Сумма в ответе должна быть 1.00, получена: {body['sum']['amount']}"
            )
            assert body["sum"]["currency"] == 643, (
                f"Валюта должна быть 643, получена: {body['sum']['currency']}"
            )
            print(f"Сумма в ответе: {body['sum']['amount']} {body['sum']['currency']}")
        elif response.status_code not in [200, 202]:
            print(f"Статус {response.status_code} - проверка суммы платежа невозможна")

    def test_error_response_structure(self, api_client, payment_payload):
        """
        Структура ответа при ошибке.
        """
        response = api_client.post(
            "/sinap/api/v2/terms/99/payments",
            data=payment_payload
        )

        if response.status_code not in [200, 202]:
            body = assert_valid_json_body(response, test_name="create_payment")

            assert "errorCode" in body, "Ответ ошибки должен содержать errorCode"
            print(f"Код ошибки: {body.get('errorCode')}")

    def test_save_payment_id_for_next_test(self, api_client, payment_payload):
        """
        Сохраняем ID платежа для теста 4.

        Всегда сохраняем отправленный ID, чтобы тест 4 мог его использовать,
        даже если сервер вернул ошибку авторизации.
        """
        sent_id = payment_payload["id"]

        response = api_client.post(
            "/sinap/api/v2/terms/99/payments",
            data=payment_payload
        )

        # Сохраняем ID в переменную класса
        TestCreatePayment.created_payment_id = sent_id
        print(f"ID платежа сохранён для теста 4: {sent_id}")

        # Если сервер вернул другой ID - логируем
        if response.status_code in [200, 202]:
            body = assert_valid_json_body(response, test_name="create_payment")
            if body.get("id") != sent_id:
                print(f"Сервер вернул другой ID: {body.get('id')}")
        elif response.status_code not in [200, 202]:
            print(f"Статус {response.status_code} - проверка id невозможна")
