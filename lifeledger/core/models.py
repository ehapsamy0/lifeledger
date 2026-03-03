from django.db import models
from django.utils.translation import gettext_lazy as _


class Party(models.Model):
    class PartyType(models.TextChoices):
        CLIENT = "client", _("Client")
        TENANT = "tenant", _("Tenant")
        VENDOR = "vendor", _("Vendor")
        OTHER = "other", _("Other")

    class Status(models.TextChoices):
        ACTIVE = "active", _("Active")
        INACTIVE = "inactive", _("Inactive")

    name = models.CharField(_("Name"), max_length=255)
    type = models.CharField(
        _("Type"),
        max_length=20,
        choices=PartyType.choices,
        default=PartyType.CLIENT,
    )
    status = models.CharField(
        _("Status"),
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    email = models.EmailField(_("Email"), blank=True)
    phone = models.CharField(_("Phone"), max_length=50, blank=True)
    mobile = models.CharField(_("Mobile"), max_length=50, blank=True)
    address = models.TextField(_("Address"), blank=True)
    card_number = models.CharField(_("Card number"), max_length=100, blank=True)
    feddans = models.DecimalField(_("Feddans"), max_digits=10, decimal_places=2, blank=True, null=True)
    notes = models.TextField(_("Notes"), blank=True)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)

    class Meta:
        verbose_name = _("Party")
        verbose_name_plural = _("Parties")
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    @property
    def is_client(self) -> bool:
        return self.type == self.PartyType.CLIENT
