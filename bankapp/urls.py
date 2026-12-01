from django.urls import path
from . import views

urlpatterns = [
    path("search/", views.search),
    path("account/<int:acc_id>/", views.account),
]