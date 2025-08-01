import pytest
from django.urls import reverse

from stripe_app.models import Item, Order


@pytest.mark.django_db
def test_buy_item_view(client):
    item = Item.objects.create(name="Test", price="5.00", currency="usd")
    response = client.post(reverse("buy_item", args=[item.id]))
    assert response.status_code == 200
    data = response.json()
    assert "client_secret" in data
    assert data["currency"] == "usd"


@pytest.mark.django_db
def test_buy_order_view(client):
    item = Item.objects.create(name="Test", price="10.00", currency="usd")
    order = Order.objects.create()
    order.items.add(item)

    response = client.post(reverse("buy_order", args=[order.id]))
    assert response.status_code == 200
    data = response.json()
    assert "client_secret" in data
    assert data["amount"] == 1000
