from django import template

from ..services import get_admin_dashboard_data

register = template.Library()


@register.simple_tag
def admin_dashboard_data():
    return get_admin_dashboard_data()
