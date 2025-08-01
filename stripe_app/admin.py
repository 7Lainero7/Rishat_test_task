from django.contrib import admin

from stripe_app.models import Item, Order, OrderItem, Discount, Tax

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1
    autocomplete_fields = ["item"]

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    inlines = [OrderItemInline]
    list_display = ["id", "total_amount", "currency", "created_at"]
    readonly_fields = ["stripe_payment_intent_id", "stripe_client_secret"]

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    search_fields = ["name"]

admin.site.register(Discount)
admin.site.register(Tax)


