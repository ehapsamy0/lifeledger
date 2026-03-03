from allauth.account.decorators import secure_admin_login
from allauth.account.models import EmailAddress
from allauth.mfa.models import Authenticator
from allauth.socialaccount.admin import SocialAppAdmin as BaseSocialAppAdmin
from allauth.socialaccount.admin import SocialTokenAdmin as BaseSocialTokenAdmin
from allauth.socialaccount.models import SocialAccount
from allauth.socialaccount.models import SocialApp
from allauth.socialaccount.models import SocialToken
from django.conf import settings
from django.contrib import admin
from django.contrib.admin.sites import NotRegistered
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group
from django.contrib.sites.admin import SiteAdmin as BaseSiteAdmin
from django.contrib.sites.models import Site
from django.utils.translation import gettext_lazy as _
from unfold.forms import AdminPasswordChangeForm

from ..admin_base import BaseModelAdmin
from .forms import UserAdminChangeForm
from .forms import UserAdminCreationForm
from .models import User

if settings.DJANGO_ADMIN_FORCE_ALLAUTH:
    # Force the `admin` sign in process to go through the `django-allauth` workflow:
    # https://docs.allauth.org/en/latest/common/admin.html#admin
    admin.autodiscover()
    admin.site.login = secure_admin_login(admin.site.login)  # type: ignore[method-assign]

# try:
#     admin.site.unregister(Group)
# except NotRegistered:
#     pass

try:
    admin.site.unregister(Group)
except NotRegistered:
    pass


try:
    admin.site.unregister(Site)
except NotRegistered:
    pass

try:
    admin.site.unregister(Site)
except NotRegistered:
    pass



try:
    admin.site.unregister(Site)
except NotRegistered:
    pass


try:
    admin.site.unregister(EmailAddress)
except NotRegistered:
    pass


try:
    admin.site.unregister(SocialAccount)
except NotRegistered:
    pass

try:
    admin.site.unregister(Authenticator)
except NotRegistered:
    pass

try:
    admin.site.unregister(SocialApp)
except NotRegistered:
    pass

try:
    admin.site.unregister(SocialToken)
except NotRegistered:
    pass

try:
    admin.site.unregister(SocialToken)
except NotRegistered:
    pass    



@admin.register(User)
class UserAdmin(BaseUserAdmin, BaseModelAdmin):
    form = UserAdminChangeForm
    add_form = UserAdminCreationForm
    change_password_form = AdminPasswordChangeForm
    fieldsets = (
        (None, {"fields": ("username", "password")}),
        (_("Personal info"), {"fields": ("name", "email")}),
        (
            _("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (_("Important dates"), {"fields": ("last_login", "date_joined")}),
    )
    list_display = ["username", "name", "is_superuser"]
    search_fields = ["name"]
