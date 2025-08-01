from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class BaseModel(models.Model):
    id = models.AutoField(primary_key=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Item(BaseModel):
    CURRENCY_CHOICES = [
        ("usd", "USD"),
        ("eur", "EUR"),
    ]

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.50"))]
    )
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default="usd")

    def clean(self):
        if self.currency == "usd" and self.price < Decimal("0.50"):
            raise ValidationError("Minimum price for USD is $0.50")
        elif self.currency == "eur" and self.price < Decimal("0.50"):
            raise ValidationError("Minimum price for EUR is €0.50")

    def __str__(self):
        return f"{self.name} ({self.price} {self.currency.upper()})"


class Discount(BaseModel):
    name = models.CharField(max_length=255)
    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    stripe_coupon_id = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.name} - {self.percentage}%"


class Tax(BaseModel):
    TAX_TYPE_CHOICES = [
        ("vat", "VAT"),
        ("sales_tax", "Sales Tax"),
        ("gst", "GST"),
    ]

    name = models.CharField(max_length=255)
    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    stripe_tax_id = models.CharField(max_length=255, blank=True)
    tax_type = models.CharField(max_length=20, choices=TAX_TYPE_CHOICES, default="vat")
    inclusive = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} - {self.percentage}% ({self.get_tax_type_display()})"


class Order(BaseModel):
    items = models.ManyToManyField(Item, through="OrderItem")
    discount = models.ForeignKey(
        Discount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
    )
    tax = models.ForeignKey(
        Tax, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders"
    )
    stripe_payment_intent_id = models.CharField(max_length=255, blank=True)
    stripe_client_secret = models.CharField(max_length=255, blank=True)

    def clean(self):
        if not self.pk:
            return

        currencies = {oi.item.currency for oi in self.order_items.all()}
        if len(currencies) > 1:
            raise ValidationError("All items in the order must have the same currency.")

    def total_amount_without_taxes(self):
        if not self.pk:
            return Decimal("0.00")
        return sum(oi.line_total() for oi in self.order_items.all())

    def discount_amount(self):
        if not self.discount:
            return Decimal("0")
        return self.total_amount_without_taxes() * (self.discount.percentage / Decimal("100"))

    def tax_amount(self):
        if not self.tax:
            return Decimal("0")
        taxable_amount = self.total_amount_without_taxes() - self.discount_amount()
        return taxable_amount * (self.tax.percentage / Decimal("100"))

    def total_amount(self):
        total = self.total_amount_without_taxes()
        total -= self.discount_amount()
        total += self.tax_amount()
        return round(total, 2)

    def currency(self):
        if not self.pk:
            return "unknown"
        currencies = {oi.item.currency for oi in self.order_items.all()}
        return currencies.pop() if currencies else "unknown"

    def __str__(self):
        return f"Order #{self.id} - {self.total_amount()} {self.currency().upper()}"
    
class OrderItem(BaseModel):
    order = models.ForeignKey("Order", on_delete=models.CASCADE, related_name="order_items")
    item = models.ForeignKey("Item", on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])

    def line_total(self):
        return self.item.price * self.quantity

    def __str__(self):
        return f"{self.quantity} × {self.item.name} (Order #{self.order.id})"

