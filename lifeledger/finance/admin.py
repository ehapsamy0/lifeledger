from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from unfold.decorators import display

from lifeledger.admin_base import BaseModelAdmin

from .models import Category
from .models import Transaction


@admin.register(Category)
class CategoryAdmin(BaseModelAdmin):
    list_display = ("show_name", "show_direction", "show_is_active")
    list_filter = ("scope", "direction", "is_active")
    search_fields = ("name",)
    ordering = ("name",)

    @display(
        description=_("Category"),
        header=True,
    )
    def show_name(self, obj):
        return [
            obj.name,
            obj.get_scope_display(),
        ]

    @display(
        description=_("Direction"),
        label={
            "income": "success",
            "expense": "danger",
        },
    )
    def show_direction(self, obj):
        return obj.direction

    @display(
        description=_("Active"),
        label={
            True: "success",
            False: "danger",
        },
    )
    def show_is_active(self, obj):
        return obj.is_active


@admin.register(Transaction)
class TransactionAdmin(BaseModelAdmin):
    list_display = (
        "show_category",
        "show_direction",
        "show_payment_type",
        "party",
        "farm",
        "crop_cycle",
        "expense_type",
        "show_amount",
        "occurred_at",
    )
    list_filter = ("direction", "payment_type", "occurred_at", "farm", "crop_cycle")
    mobile_list_display = (
        "show_category",
        "show_direction",
        "show_payment_type",
        "show_amount",
        "occurred_at",
    )
    search_fields = ("notes",)
    date_hierarchy = "occurred_at"
    ordering = ("-occurred_at", "-id")
    fieldsets = (
        (_("Basic info"), {"fields": ("category", "party", "direction", "amount")}),
        (_("Farm context"), {"fields": ("farm", "crop_cycle", "expense_type")}),
        (_("Payment"), {"fields": ("payment_type", "occurred_at")}),
        (_("Notes"), {"fields": ("notes",)}),
    )

    @display(
        description=_("Category"),
        header=True,
    )
    def show_category(self, obj):
        return [
            str(obj.category),
            f"{obj.amount:,.2f} EGP",
        ]

    @display(
        description=_("Direction"),
        label={
            "income": "success",
            "expense": "danger",
        },
    )
    def show_direction(self, obj):
        return obj.direction

    @display(
        description=_("Payment type"),
        label={
            "cash": "info",
            "insta": "warning",
            "other": "secondary",
        },
    )
    def show_payment_type(self, obj):
        return obj.payment_type

    @display(description=_("Amount"))
    def show_amount(self, obj):
        return f"{obj.amount:,.2f} EGP"
