from __future__ import annotations

from decimal import Decimal

from django.db import models
from django.db.models import Sum
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from lifeledger.core.models import Party
from lifeledger.finance.models import Transaction


class Loan(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", _("Active")
        PAID = "paid", _("Paid")
        OVERDUE = "overdue", _("Overdue")
        CANCELLED = "cancelled", _("Cancelled")

    party = models.ForeignKey(
        Party,
        on_delete=models.PROTECT,
        related_name="loans",
        verbose_name=_("Party"),
    )
    principal_amount = models.DecimalField(
        _("Principal amount"),
        max_digits=12,
        decimal_places=2,
    )
    issued_at = models.DateField(_("Issued at"), default=timezone.localdate)
    due_date = models.DateField(_("Due date"), blank=True, null=True)
    status = models.CharField(
        _("Status"),
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    notes = models.TextField(_("Notes"), blank=True)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Loan")
        verbose_name_plural = _("Loans")
        ordering = ["-issued_at", "-id"]

    def __str__(self) -> str:
        return f"{self.party} - {self.principal_amount}"

    @property
    def total_paid(self) -> Decimal:
        total = self.payments.aggregate(total=Sum("amount"))["total"]
        return total or Decimal("0")

    @property
    def remaining_amount(self) -> Decimal:
        return self.principal_amount - self.total_paid

    def refresh_status(self) -> None:
        if self.status == self.Status.CANCELLED:
            return

        remaining = self.remaining_amount
        if remaining <= 0:
            self.status = self.Status.PAID
        elif self.due_date and self.due_date < timezone.localdate():
            self.status = self.Status.OVERDUE
        else:
            self.status = self.Status.ACTIVE


class LoanPayment(models.Model):
    class PaymentType(models.TextChoices):
        INSTA = "insta", _("InstaPay")
        CASH = "cash", _("Cash")
        OTHER = "other", _("Other")

    loan = models.ForeignKey(
        Loan,
        on_delete=models.CASCADE,
        related_name="payments",
        verbose_name=_("Loan"),
    )
    amount = models.DecimalField(_("Amount"), max_digits=12, decimal_places=2)
    paid_at = models.DateField(_("Paid at"), default=timezone.localdate)
    payment_type = models.CharField(
        _("Payment type"),
        max_length=20,
        choices=PaymentType.choices,
        default=PaymentType.CASH,
    )
    transaction = models.ForeignKey(
        Transaction,
        on_delete=models.SET_NULL,
        related_name="loan_payments",
        verbose_name=_("Transaction"),
        blank=True,
        null=True,
    )
    notes = models.TextField(_("Notes"), blank=True)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Loan payment")
        verbose_name_plural = _("Loan payments")
        ordering = ["-paid_at", "-id"]

    def __str__(self) -> str:
        return f"{self.loan} - {self.amount}"

    def save(self, *args, **kwargs) -> None:
        super().save(*args, **kwargs)
        self.loan.refresh_status()
        self.loan.save(update_fields=["status", "updated_at"])
