# Stripe-Powered Django Store

Десктопное веб-приложение на Django для управления товарами, заказами, скидками и налогами — с интеграцией Stripe PaymentIntent. Поддержка мультивалютности, динамическое ценообразование и удобная административная панель.

## Основные возможности

- Создание заказов с несколькими товарами и количеством  
- Применение процентных скидок и налогов (включительно/исключительно)  
- Интеграция с Stripe для оплаты через PaymentIntent  
- Поддержка нескольких валют (`USD`, `EUR`)  
- Точные расчёты итоговой стоимости с учетом количества, скидок и налогов  
- Административная панель с возможностью редактирования `OrderItem` прямо в интерфейсе  
- JSON-файл с примерными данными для загрузки  

## Технологии

- Django 5.2+  
- Stripe API  
- SQLite (по умолчанию)  
- Python 3.12+  

## Установка

### Клонирование репозитория

```bash
git clone https://github.com/7Lainero7/Rishat_test_task.git
cd Rishat_test_task
```

### Создание и активация виртуального окружения

```bash
python -m venv .venv
# На Unix/Linux/macOS:
source .venv/bin/activate
# На Windows:
.venv\Scripts\activate
```

### Установка зависимостей

```bash
pip install -r requirements.txt
```

### Настройка переменных окружения

Создайте файл `.env` в корне проекта и добавьте туда ваши ключи Stripe:

```env
DEBUG=True
SECRET_KEY=django-insecure-8qg7c8r0!nms++8-ogws&vg!3^(ht7_gjmmjn0xl3q7
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

STRIPE_SECRET_KEY=sk_test_******
STRIPE_PUBLISHABLE_KEY=pk_test_******

```

### Миграции и загрузка тестовых данных

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py loaddata stripe_app/fixtures/load_data.json
```

## Тестирование

Запуск тестов:

```bash
pytest
```

**Покрытие тестами:**

- Точность расчёта итоговой стоимости заказа  
- Корректность работы с несколькими валютами  
- Ответы Stripe-вьюх  

## Административная панель

Создайте суперпользователя:

```bash
python manage.py createsuperuser
```

Запустите сервер:

```bash
python manage.py runserver
```

Перейдите по адресу [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/) для управления:

- Товарами (Items)  
- Заказами (Orders)  
- Элементами заказа (OrderItems)  
- Скидками (Discounts)  
- Налогами (Taxes)  

## API интеграции со Stripe

| Метод | URL | Описание |
|---------|------------------------------|----------------------------------------------------------|
| GET     | `/item/<id>/`                | Страница товара с интеграцией Stripe.js                   |
| GET     | `/order/<id>/`               | Страница заказа с интеграцией Stripe.js                  |
| POST    | `/buy/item/<id>/`            | Создание PaymentIntent для товара                         |
| POST    | `/buy/order/<id>/`           | Создание PaymentIntent для заказа                         |

## Пример данных (Fixture)

Файл находится по пути `stripe_app/fixtures/load_data.json`. Включает:

- 2 товара: Кофе и Чай  
- 1 скидку: 10%  
- 1 налог: 20% VAT  
- 1 заказ с количеством 