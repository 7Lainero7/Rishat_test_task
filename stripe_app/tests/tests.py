from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError

from stripe_app.models import Discount, Item, Order, Tax


@pytest.mark.django_db
def test_order_total_amount():
    item = Item.objects.create(name="Test", price=Decimal("10.00"), currency="usd")
    discount = Discount.objects.create(name="10% Off", percentage=Decimal("10.00"))
    tax = Tax.objects.create(name="VAT", percentage=Decimal("20.00"), tax_type="vat")

    order = Order.objects.create(discount=discount, tax=tax)
    order.items.add(item)

    expected_total = Decimal("10.00") * (1 - Decimal("0.10")) * (1 + Decimal("0.20"))
    assert order.total_amount() == round(expected_total, 2)


@pytest.mark.django_db
def test_order_currency_consistency():
    item1 = Item.objects.create(name="A", price=Decimal("5.00"), currency="usd")
    item2 = Item.objects.create(name="B", price=Decimal("5.00"), currency="eur")
    order = Order(discount=None, tax=None)
    order.save()
    order.items.set([item1, item2])

    with pytest.raises(ValidationError):
        order.full_clean()
