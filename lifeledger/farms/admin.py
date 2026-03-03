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

from .models import Crop
from .models import CropCycle
from .models import ExpenseType
from .models import Farm
from .models import Plot


@admin.register(Farm)
class FarmAdmin(BaseModelAdmin):
    list_display = ("show_name", "created_at")
    search_fields = ("name", "location")
    ordering = ("name",)

    @display(
        description=_("Farm"),
        header=True,
    )
    def show_name(self, obj):
        return [
            obj.name,
            obj.location or "—",
        ]


@admin.register(Plot)
class PlotAdmin(BaseModelAdmin):
    list_display = ("show_name", "area_feddans")
    list_filter = ("farm",)
    search_fields = ("name", "farm__name")
    ordering = ("name",)

    @display(
        description=_("Plot"),
        header=True,
    )
    def show_name(self, obj):
        return [
            obj.name,
            str(obj.farm),
        ]


@admin.register(Crop)
class CropAdmin(BaseModelAdmin):
    list_display = ("show_name", "created_at")
    search_fields = ("name",)
    ordering = ("name",)

    @display(
        description=_("Crop"),
        header=True,
    )
    def show_name(self, obj):
        return [
            obj.name,
            obj.created_at.strftime("%Y-%m-%d") if obj.created_at else "—",
        ]


@admin.register(ExpenseType)
class ExpenseTypeAdmin(BaseModelAdmin):
    list_display = ("show_name", "show_is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)
    ordering = ("name",)

    @display(
        description=_("Expense type"),
        header=True,
    )
    def show_name(self, obj):
        return [
            obj.name,
            _("Active") if obj.is_active else _("Inactive"),
        ]

    @display(
        description=_("Active"),
        label={
            True: "success",
            False: "danger",
        },
    )
    def show_is_active(self, obj):
        return obj.is_active


@admin.register(CropCycle)
class CropCycleAdmin(BaseModelAdmin):
    list_display = (
        "show_crop",
        "show_status",
        "start_date",
        "end_date",
        "area_feddans",
        "show_total_cost",
        "show_total_revenue",
        "show_net_profit",
    )
    list_filter = ("status", "farm", "crop", "start_date")
    mobile_list_display = ("show_crop", "show_status", "show_net_profit", "start_date")
    search_fields = ("crop__name", "farm__name", "season_label")
    date_hierarchy = "start_date"
    ordering = ("-start_date", "-id")

    fieldsets = (
        (_("Basic info"), {"fields": ("farm", "crop", "plot", "status")}),
        (
            _("Season"),
            {"fields": ("season_label", "start_date", "end_date", "area_feddans")},
        ),
        (_("Notes"), {"fields": ("notes",)}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(
            total_cost=Coalesce(
                Sum(
                    "transactions__amount",
                    filter=Q(transactions__direction=Transaction.Direction.EXPENSE),
                ),
                Value(0),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            ),
            total_revenue=Coalesce(
                Sum(
                    "transactions__amount",
                    filter=Q(transactions__direction=Transaction.Direction.INCOME),
                ),
                Value(0),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            ),
        )

    @display(
        description=_("Crop cycle"),
        header=True,
    )
    def show_crop(self, obj):
        return [
            str(obj.crop),
            str(obj.farm),
        ]

    @display(
        description=_("Status"),
        label={
            "planned": "secondary",
            "active": "info",
            "harvested": "success",
            "closed": "warning",
        },
    )
    def show_status(self, obj):
        return obj.status

    @display(description=_("Total cost"))
    def show_total_cost(self, obj):
        return f"{obj.total_cost:,.2f} EGP"

    @display(description=_("Total revenue"))
    def show_total_revenue(self, obj):
        return f"{obj.total_revenue:,.2f} EGP"

    @display(description=_("Net profit"))
    def show_net_profit(self, obj):
        val = obj.total_revenue - obj.total_cost
        return f"{val:,.2f} EGP"
