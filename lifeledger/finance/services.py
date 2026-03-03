from __future__ import annotations

from datetime import date
from datetime import datetime

from django.db.models import DecimalField
from django.db.models import Q
from django.db.models import Sum
from django.db.models import Value
from django.db.models.functions import Coalesce
from django.db.models.functions import TruncMonth
from django.utils import timezone
from django.utils.translation import gettext as _

from .models import Transaction


def _month_start(value: date) -> date:
    return value.replace(day=1)


def _add_months(value: date, months: int) -> date:
    year = value.year + (value.month - 1 + months) // 12
    month = (value.month - 1 + months) % 12 + 1
    return date(year, month, 1)


def _to_float(value) -> float:
    return float(value or 0)


def _as_date(value) -> date:
    if isinstance(value, datetime):
        return value.date()
    return value


def _sum_amount(qs) -> float:
    total = qs.aggregate(
        total=Coalesce(
            Sum("amount"),
            Value(0),
            output_field=DecimalField(max_digits=12, decimal_places=2),
        ),
    )["total"]
    return _to_float(total)


def _category_breakdown(start: date, end: date, direction: str, limit: int = 6) -> dict:
    rows = (
        Transaction.objects.filter(
            occurred_at__gte=start,
            occurred_at__lt=end,
            direction=direction,
        )
        .values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )

    labels: list[str] = []
    data: list[float] = []
    other_total = 0.0

    for index, row in enumerate(rows):
        name = row["category__name"] or "-"
        total = _to_float(row["total"])
        if index < limit:
            labels.append(name)
            data.append(total)
        else:
            other_total += total

    if other_total:
        labels.append(_("Other"))
        data.append(other_total)

    if not labels:
        labels = ["-"]
        data = [0.0]

    return {"labels": labels, "data": data}


def get_admin_dashboard_data() -> dict:
    today = timezone.localdate()
    month_start = _month_start(today)
    next_month = _add_months(month_start, 1)
    year_start = date(today.year, 1, 1)
    next_year = date(today.year + 1, 1, 1)

    month_income = _sum_amount(
        Transaction.objects.filter(
            occurred_at__gte=month_start,
            occurred_at__lt=next_month,
            direction=Transaction.Direction.INCOME,
        )
    )
    month_expense = _sum_amount(
        Transaction.objects.filter(
            occurred_at__gte=month_start,
            occurred_at__lt=next_month,
            direction=Transaction.Direction.EXPENSE,
        )
    )

    year_income = _sum_amount(
        Transaction.objects.filter(
            occurred_at__gte=year_start,
            occurred_at__lt=next_year,
            direction=Transaction.Direction.INCOME,
        )
    )
    year_expense = _sum_amount(
        Transaction.objects.filter(
            occurred_at__gte=year_start,
            occurred_at__lt=next_year,
            direction=Transaction.Direction.EXPENSE,
        )
    )

    month_net = month_income - month_expense
    year_net = year_income - year_expense

    cashflow_start = _add_months(month_start, -11)
    cashflow_rows = (
        Transaction.objects.filter(occurred_at__gte=cashflow_start, occurred_at__lt=next_month)
        .annotate(month=TruncMonth("occurred_at"))
        .values("month")
        .annotate(
            income=Coalesce(
                Sum("amount", filter=Q(direction=Transaction.Direction.INCOME)),
                Value(0),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            ),
            expense=Coalesce(
                Sum("amount", filter=Q(direction=Transaction.Direction.EXPENSE)),
                Value(0),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            ),
        )
        .order_by("month")
    )

    cashflow_map = {_as_date(row["month"]): row for row in cashflow_rows}
    cashflow_labels: list[str] = []
    cashflow_income: list[float] = []
    cashflow_expense: list[float] = []

    for index in range(12):
        month = _add_months(cashflow_start, index)
        row = cashflow_map.get(month)
        cashflow_labels.append(month.strftime("%Y-%m"))
        cashflow_income.append(_to_float(row["income"]) if row else 0.0)
        cashflow_expense.append(_to_float(row["expense"]) if row else 0.0)

    return {
        "month": {
            "income": month_income,
            "expense": month_expense,
            "net": month_net,
        },
        "year": {
            "income": year_income,
            "expense": year_expense,
            "net": year_net,
        },
        "cashflow": {
            "labels": cashflow_labels,
            "income": cashflow_income,
            "expense": cashflow_expense,
        },
        "income_by_category": _category_breakdown(
            year_start,
            next_year,
            Transaction.Direction.INCOME,
        ),
        "expense_by_category": _category_breakdown(
            year_start,
            next_year,
            Transaction.Direction.EXPENSE,
        ),
    }
