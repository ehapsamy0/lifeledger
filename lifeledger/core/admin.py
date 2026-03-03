from django.contrib import admin
from django.db.models import DecimalField
from django.db.models import Q
from django.db.models import Sum
from django.db.models import Value
from django.db.models.functions import Coalesce
from django.utils.translation import gettext_lazy as _
from unfold.decorators import display

from lifeledger.admin_base import BaseModelAdmin
from lifeledger.finance.models import Transaction

from .models import Party


@admin.register(Party)
class PartyAdmin(BaseModelAdmin):
    list_display = (
        "show_name",
        "show_type",
        "show_status",
        "email",
        "phone",
        "mobile",
        "show_total_collected",
        "created_at",
    )
    list_filter = ("type", "status", "created_at")
    mobile_list_display = ("show_name", "show_type", "show_status", "show_total_collected", "created_at")
    search_fields = ("name", "email", "phone", "mobile", "card_number")
    ordering = ("name",)
    fieldsets = (
        (_("Basic info"), {"fields": ("name", "type", "status")}),
        (_("Contact"), {"fields": ("email", "phone", "mobile", "address")}),
        (_("Details"), {"fields": ("card_number", "feddans")}),
        (_("Notes"), {"fields": ("notes",)}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(
            total_collected=Coalesce(
                Sum(
                    "transactions__amount",
                    filter=Q(transactions__direction=Transaction.Direction.INCOME),
                ),
                Value(0),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            ),
        )

    @display(
        description=_("Name"),
        header=True,
    )
    def show_name(self, obj):
        return [
            obj.name,
            obj.get_type_display(),
        ]

    @display(
        description=_("Type"),
        label={
            "client": "success",
            "tenant": "info",
            "vendor": "warning",
            "other": "secondary",
        },
    )
    def show_type(self, obj):
        return obj.type

    @display(
        description=_("Status"),
        label={
            "active": "success",
            "inactive": "danger",
        },
    )
    def show_status(self, obj):
        return obj.status

    @display(description=_("Total collected"))
    def show_total_collected(self, obj):
        return f"{obj.total_collected:,.2f} EGP"
