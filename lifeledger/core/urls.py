from django.urls import path

from .views import ClientDetailView
from .views import ClientListView

app_name = "clients"

urlpatterns = [
    path("", ClientListView.as_view(), name="list"),
    path("<int:pk>/", ClientDetailView.as_view(), name="detail"),
]
