"""Rentals and rate setting URL routes."""

from django.urls import re_path

from .views import MyRentalsView, RateSettingsView, RentalListCreateView

urlpatterns = [
    re_path(r"^settings/rates/?$", RateSettingsView.as_view(), name="settings-rates"),
    re_path(r"^rentals/?$", RentalListCreateView.as_view(), name="rentals-list-create"),
    re_path(r"^my/rentals/?$", MyRentalsView.as_view(), name="my-rentals"),
]
