# QIWI Wallet API — Автотесты

Тестовое задание для МКК «Луна» (бренд Небус).

## 📋 О проекте

Автотесты API QIWI Кошелька на основе документации.  
Проект демонстрирует подход к тестированию контрактов API.

**Особенность:** тесты работают без реального токена — проверяют контракты
(структуру ответов, коды ошибок) даже при 401/403. Токен в рамках представленной 
документации больше не выдается, поэтому запросы для токена не были реализованы

## 🧠 Логика тестирования

| Пункт | Endpoint | Что проверяем |
|-------|----------|---------------|
| **1. Доступность** | `GET /payment-history/v2/persons/{wallet}/payments?rows=1` | Коды ответов, структура ошибок и данных |
| **2. Баланс** | `GET /funding-sources/v2/persons/{wallet}/accounts` | `balance.amount > 0`, структура счетов |
| **3. Создание** | `POST /sinap/api/v2/terms/99/payments` | Корректность запроса, статус WAITING |
| **4. Исполнение** | `GET /sinap/api/v2/terms/99/payments/{id}` | Статус платежа, допустимые значения |

## 🛠 Стек

- **Python 3.11+**
- **pytest** — запуск тестов
- **requests** — HTTP-клиент
- **pytest-playwright** — для будущих UI-тестов
- **python-dotenv** — конфигурация через .env

## 🚀 Быстрый старт

### 1. Клонирование и установка

```bash
git clone https://github.com/RusVladost/testLuna
cd nebus-qiwi-tests

# Создаём виртуальное окружение
python -m venv venv

# Активируем (Windows)
venv\Scripts\activate
# Или (Linux/Mac)
source venv/bin/activate

# Устанавливаем зависимости
pip install -r requirements.txt