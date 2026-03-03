from django.db.models import DecimalField
from django.db.models import Q
from django.db.models import Sum
from django.db.models import Value
from django.db.models.functions import Coalesce
from django.views.generic import DetailView
from django.views.generic import ListView

from lifeledger.finance.models import Transaction

from .models import Party


class ClientListView(ListView):
    model = Party
    template_name = "core/client_list.html"
    context_object_name = "clients"

    def get_queryset(self):
        return (
            Party.objects.filter(type=Party.PartyType.CLIENT)
            .annotate(
                total_collected=Coalesce(
                    Sum(
                        "transactions__amount",
                        filter=Q(transactions__direction=Transaction.Direction.INCOME),
                    ),
                    Value(0),
                    output_field=DecimalField(max_digits=12, decimal_places=2),
                ),
            )
            .order_by("name")
        )


class ClientDetailView(DetailView):
    model = Party
    template_name = "core/client_detail.html"
    context_object_name = "client"

    def get_queryset(self):
        return (
            Party.objects.filter(type=Party.PartyType.CLIENT)
            .annotate(
                total_collected=Coalesce(
                    Sum(
                        "transactions__amount",
                        filter=Q(transactions__direction=Transaction.Direction.INCOME),
                    ),
                    Value(0),
                    output_field=DecimalField(max_digits=12, decimal_places=2),
                ),
            )
        )
