from django.http import Http404
from django.shortcuts import render
from django.views.decorators.http import require_GET

from stripe_app.models import Item


@require_GET
def item_page(request, item_id):
    try:
        item = Item.objects.get(id=item_id)
    except Item.DoesNotExist:
        raise Http404("Item not found")

    return render(request, "item_page.html", {"item": item})
