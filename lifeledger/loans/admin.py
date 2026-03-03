from django.contrib import admin
from django.db.models import DecimalField
from django.db.models import Sum
from django.db.models import Value
from django.db.models.functions import Coalesce
from django.utils.translation import gettext_lazy as _
from unfold.decorators import display

from lifeledger.admin_base import BaseModelAdmin

from .models import Loan
from .models import LoanPayment


class LoanPaymentInline(admin.TabularInline):
    model = LoanPayment
    extra = 0
    fields = ("paid_at", "amount", "payment_type", "transaction", "notes")


@admin.register(Loan)
class LoanAdmin(BaseModelAdmin):
    list_display = (
        "show_party",
        "show_principal",
        "show_total_paid",
        "show_remaining",
        "show_status",
        "issued_at",
        "due_date",
    )
    list_filter = ("status", "issued_at", "due_date")
    mobile_list_display = (
        "show_party",
        "show_status",
        "show_principal",
        "show_remaining",
    )
    search_fields = ("party__name",)
    date_hierarchy = "issued_at"
    ordering = ("-issued_at", "-id")
    inlines = [LoanPaymentInline]

    fieldsets = (
        (_("Basic info"), {"fields": ("party", "principal_amount", "status")}),
        (_("Dates"), {"fields": ("issued_at", "due_date")}),
        (_("Notes"), {"fields": ("notes",)}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(
            total_paid=Coalesce(
                Sum("payments__amount"),
                Value(0),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            ),
        )

    @display(
        description=_("Party"),
        header=True,
    )
    def show_party(self, obj):
        return [
            str(obj.party),
            f"{obj.principal_amount:,.2f} EGP",
        ]

    @display(description=_("Principal"))
    def show_principal(self, obj):
        return f"{obj.principal_amount:,.2f} EGP"

    @display(description=_("Total paid"))
    def show_total_paid(self, obj):
        return f"{obj.total_paid:,.2f} EGP"

    @display(description=_("Remaining"))
    def show_remaining(self, obj):
        return f"{obj.remaining_amount:,.2f} EGP"

    @display(
        description=_("Status"),
        label={
            "active": "info",
            "paid": "success",
            "overdue": "danger",
            "cancelled": "warning",
        },
    )
    def show_status(self, obj):
        return obj.status


@admin.register(LoanPayment)
class LoanPaymentAdmin(BaseModelAdmin):
    list_display = ("show_loan", "show_amount", "paid_at", "show_payment_type")
    list_filter = ("payment_type", "paid_at")
    search_fields = ("loan__party__name",)
    date_hierarchy = "paid_at"
    ordering = ("-paid_at", "-id")

    @display(
        description=_("Loan"),
        header=True,
    )
    def show_loan(self, obj):
        return [
            str(obj.loan.party),
            f"{obj.amount:,.2f} EGP",
        ]

    @display(description=_("Amount"))
    def show_amount(self, obj):
        return f"{obj.amount:,.2f} EGP"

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
