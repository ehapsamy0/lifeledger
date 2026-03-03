from django.db import models
from django.utils.translation import gettext_lazy as _

from lifeledger.core.models import Party
from lifeledger.farms.models import CropCycle
from lifeledger.farms.models import ExpenseType
from lifeledger.farms.models import Farm


class Category(models.Model):
    class Scope(models.TextChoices):
        BUSINESS = "business", _("Business")
        PERSONAL = "personal", _("Personal")
        ASSET = "asset", _("Asset")

    class Direction(models.TextChoices):
        INCOME = "income", _("Income")
        EXPENSE = "expense", _("Expense")

    name = models.CharField(_("Name"), max_length=150)
    scope = models.CharField(
        _("Scope"),
        max_length=20,
        choices=Scope.choices,
        default=Scope.BUSINESS,
    )
    direction = models.CharField(
        _("Direction"),
        max_length=20,
        choices=Direction.choices,
        default=Direction.EXPENSE,
    )
    is_active = models.BooleanField(_("Active"), default=True)

    class Meta:
        verbose_name = _("Category")
        verbose_name_plural = _("Categories")
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Transaction(models.Model):
    class Direction(models.TextChoices):
        INCOME = "income", _("Income")
        EXPENSE = "expense", _("Expense")

    class PaymentType(models.TextChoices):
        INSTA = "insta", _("InstaPay")
        CASH = "cash", _("Cash")
        OTHER = "other", _("Other")

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="transactions",
        verbose_name=_("Category"),
    )
    farm = models.ForeignKey(
        Farm,
        on_delete=models.SET_NULL,
        related_name="transactions",
        verbose_name=_("Farm"),
        blank=True,
        null=True,
    )
    crop_cycle = models.ForeignKey(
        CropCycle,
        on_delete=models.SET_NULL,
        related_name="transactions",
        verbose_name=_("Crop cycle"),
        blank=True,
        null=True,
    )
    expense_type = models.ForeignKey(
        ExpenseType,
        on_delete=models.SET_NULL,
        related_name="transactions",
        verbose_name=_("Expense type"),
        blank=True,
        null=True,
    )
    party = models.ForeignKey(
        Party,
        on_delete=models.SET_NULL,
        related_name="transactions",
        verbose_name=_("Party"),
        blank=True,
        null=True,
    )
    amount = models.DecimalField(_("Amount"), max_digits=12, decimal_places=2)
    direction = models.CharField(
        _("Direction"),
        max_length=20,
        choices=Direction.choices,
    )
    payment_type = models.CharField(
        _("Payment type"),
        max_length=20,
        choices=PaymentType.choices,
        default=PaymentType.CASH,
    )
    occurred_at = models.DateField(_("Date"))
    notes = models.TextField(_("Notes"), blank=True)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Transaction")
        verbose_name_plural = _("Transactions")
        ordering = ["-occurred_at", "-id"]

    def __str__(self) -> str:
        return f"{self.get_direction_display()} {self.amount}"
