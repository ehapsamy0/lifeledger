from __future__ import annotations

from decimal import Decimal

from django.db import models
from django.db.models import Sum
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from django.apps import apps


class Farm(models.Model):
    name = models.CharField(_("Name"), max_length=200)
    location = models.CharField(_("Location"), max_length=255, blank=True)
    notes = models.TextField(_("Notes"), blank=True)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Farm")
        verbose_name_plural = _("Farms")
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Plot(models.Model):
    farm = models.ForeignKey(
        Farm,
        on_delete=models.CASCADE,
        related_name="plots",
        verbose_name=_("Farm"),
    )
    name = models.CharField(_("Name"), max_length=200)
    area_feddans = models.DecimalField(
        _("Area (feddans)"),
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )
    notes = models.TextField(_("Notes"), blank=True)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Plot")
        verbose_name_plural = _("Plots")
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.farm} - {self.name}"


class Crop(models.Model):
    name = models.CharField(_("Name"), max_length=200)
    notes = models.TextField(_("Notes"), blank=True)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Crop")
        verbose_name_plural = _("Crops")
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class ExpenseType(models.Model):
    name = models.CharField(_("Name"), max_length=200)
    is_active = models.BooleanField(_("Active"), default=True)
    notes = models.TextField(_("Notes"), blank=True)

    class Meta:
        verbose_name = _("Expense type")
        verbose_name_plural = _("Expense types")
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class CropCycle(models.Model):
    class Status(models.TextChoices):
        PLANNED = "planned", _("Planned")
        ACTIVE = "active", _("Active")
        HARVESTED = "harvested", _("Harvested")
        CLOSED = "closed", _("Closed")

    farm = models.ForeignKey(
        Farm,
        on_delete=models.PROTECT,
        related_name="crop_cycles",
        verbose_name=_("Farm"),
    )
    crop = models.ForeignKey(
        Crop,
        on_delete=models.PROTECT,
        related_name="crop_cycles",
        verbose_name=_("Crop"),
    )
    plot = models.ForeignKey(
        Plot,
        on_delete=models.SET_NULL,
        related_name="crop_cycles",
        verbose_name=_("Plot"),
        blank=True,
        null=True,
    )
    season_label = models.CharField(_("Season"), max_length=100, blank=True)
    status = models.CharField(
        _("Status"),
        max_length=20,
        choices=Status.choices,
        default=Status.PLANNED,
    )
    start_date = models.DateField(_("Start date"), default=timezone.localdate)
    end_date = models.DateField(_("End date"), blank=True, null=True)
    area_feddans = models.DecimalField(
        _("Area (feddans)"),
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )
    notes = models.TextField(_("Notes"), blank=True)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Crop cycle")
        verbose_name_plural = _("Crop cycles")
        ordering = ["-start_date", "-id"]

    def __str__(self) -> str:
        label = self.season_label or self.start_date.strftime("%Y")
        return f"{self.crop} - {label}"

    @property
    def total_cost(self) -> Decimal:
        Transaction = apps.get_model("finance", "Transaction")
        total = self.transactions.filter(direction=Transaction.Direction.EXPENSE).aggregate(
            total=Sum("amount"),
        )["total"]
        return total or Decimal("0")

    @property
    def total_revenue(self) -> Decimal:
        Transaction = apps.get_model("finance", "Transaction")
        total = self.transactions.filter(direction=Transaction.Direction.INCOME).aggregate(
            total=Sum("amount"),
        )["total"]
        return total or Decimal("0")

    @property
    def net_profit(self) -> Decimal:
        return self.total_revenue - self.total_cost

    @property
    def cost_per_feddan(self) -> Decimal:
        if not self.area_feddans:
            return Decimal("0")
        return self.total_cost / self.area_feddans

    @property
    def revenue_per_feddan(self) -> Decimal:
        if not self.area_feddans:
            return Decimal("0")
        return self.total_revenue / self.area_feddans

    @property
    def margin_percent(self) -> Decimal:
        if self.total_revenue == 0:
            return Decimal("0")
        return (self.net_profit / self.total_revenue) * Decimal("100")

    def expense_breakdown(self):
        Transaction = apps.get_model("finance", "Transaction")
        return (
            self.transactions.filter(direction=Transaction.Direction.EXPENSE)
            .values("expense_type__name")
            .annotate(total=Sum("amount"))
            .order_by("-total")
        )
