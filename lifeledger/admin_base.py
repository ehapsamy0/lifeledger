from unfold.admin import ModelAdmin
from unfold.admin import StackedInline
from unfold.admin import TabularInline


class BaseModelAdmin(ModelAdmin):
    compressed_fields = True
    warn_unsaved_form = True
    list_fullwidth = True
    mobile_list_display = None

    @staticmethod
    def _is_mobile_request(request) -> bool:
        user_agent = (request.META.get("HTTP_USER_AGENT") or "").lower()
        mobile_tokens = ("mobile", "iphone", "android", "ipod", "ipad")
        return any(token in user_agent for token in mobile_tokens)

    def get_list_display(self, request):
        if self.mobile_list_display and self._is_mobile_request(request):
            return self.mobile_list_display
        return super().get_list_display(request)

    class Media:
        css = {"all": ("css/admin-rtl.css", "css/admin-mobile.css", "css/admin-list.css")}
        js = ("js/admin-rtl.js", "js/admin-card-grid.js")


class BaseStackedInline(StackedInline):
    pass


class BaseTabularInline(TabularInline):
    pass
