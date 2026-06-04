
import pytest
from conftest import assert_valid_json_body


@pytest.mark.balance
class TestBalance:
    def test_accounts_endpoint_accessible(self, api_client, wallet_number):
        response = api_client.get(
            f"/funding-sources/v2/persons/{wallet_number}/accounts"
        )

        assert response.status_code < 500, (
            f"Сервис недоступен! Статус: {response.status_code}"
        )
        print(f"Эндпоинт ответил статусом {response.status_code}")

    def test_content_type_is_json(self, api_client, wallet_number):
        response = api_client.get(
            f"/funding-sources/v2/persons/{wallet_number}/accounts"
        )

        content_type = response.headers.get("Content-Type", "")
        assert "application/json" in content_type, (
            f"Content-Type должен быть JSON, получен: '{content_type}'"
        )
        print(f"Content-Type: {content_type}")

    def test_success_response_structure(self, api_client, wallet_number):

        response = api_client.get(
            f"/funding-sources/v2/persons/{wallet_number}/accounts"
        )

        if response.status_code == 200:
            body = assert_valid_json_body(response, test_name="balance")

            # Проверяем наличие массива accounts
            assert "accounts" in body, "Ответ должен содержать поле 'accounts'"
            assert isinstance(body["accounts"], list), "'accounts' должен быть массивом"
            assert len(body["accounts"]) > 0, "Массив 'accounts' не должен быть пустым"

            # Проверяем каждый счёт
            for i, account in enumerate(body["accounts"]):
                # Обязательные поля
                required_fields = ["alias", "balance", "hasBalance", "currency", "type"]
                for field in required_fields:
                    assert field in account, (
                        f"Счёт #{i + 1}: отсутствует поле '{field}'"
                    )

                # Структура balance
                assert isinstance(account["balance"], dict), (
                    f"Счёт #{i + 1}: balance должен быть объектом"
                )
                assert "amount" in account["balance"], (
                    f"Счёт #{i + 1}: balance должен содержать amount"
                )
                assert "currency" in account["balance"], (
                    f"Счёт #{i + 1}: balance должен содержать currency"
                )

            print(f"Структура ответа корректна. Найдено счетов: {len(body['accounts'])}")

        elif response.status_code != 200:
            print(f"Статус {response.status_code} - структура ответа не проверяется")

    def test_balance_greater_than_zero(self, api_client, wallet_number):

        response = api_client.get(
            f"/funding-sources/v2/persons/{wallet_number}/accounts"
        )

        if response.status_code == 200:
            body = assert_valid_json_body(response, test_name="balance")

            for i, account in enumerate(body["accounts"]):
                alias = account.get("alias", f"счёт #{i + 1}")
                balance = account["balance"]["amount"]
                currency = account["balance"]["currency"]

                assert balance > 0, (
                    f"{alias}: баланс = {balance} {currency}, должен быть > 0!"
                )
                print(f"{alias}: баланс {balance} {currency} > 0")

        elif response.status_code != 200:
            print(f"Статус {response.status_code} - проверка баланса невозможна")

    def test_has_balance_flag_consistency(self, api_client, wallet_number):

        response = api_client.get(
            f"/funding-sources/v2/persons/{wallet_number}/accounts"
        )

        if response.status_code == 200:
            body = assert_valid_json_body(response, test_name="balance")

            for i, account in enumerate(body["accounts"]):
                alias = account.get("alias", f"счёт #{i + 1}")
                amount = account["balance"]["amount"]
                has_balance = account.get("hasBalance")

                if amount > 0:
                    assert has_balance is True, (
                        f"{alias}: amount={amount} > 0, но hasBalance={has_balance}"
                    )
                    print(f"{alias}: amount={amount}, hasBalance=True - консистентно")
        elif response.status_code != 200:
            print(f"Статус {response.status_code} - проверка консистентности невозможна")

    def test_error_response_structure(self, api_client, wallet_number):

        response = api_client.get(
            f"/funding-sources/v2/persons/{wallet_number}/accounts"
        )

        if response.status_code not in [200, 201]:
            body = assert_valid_json_body(response, test_name="balance")

            assert "serviceName" in body, "Ответ ошибки должен содержать serviceName"
            assert "errorCode" in body, "Ответ ошибки должен содержать errorCode"
            assert "userMessage" in body, "Ответ ошибки должен содержать userMessage"

            print(f"Структура ошибки: {body['errorCode']} - {body['userMessage']}")