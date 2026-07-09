from django.urls import path

from . import views

app_name = "journeys"

urlpatterns = [
    path("", views.home, name="home"),
    path("destinations/", views.destination_list, name="destination_list"),
    path("destinations/<slug:slug>/", views.destination_detail, name="destination_detail"),
    path("ways-to-travel/", views.way_list, name="way_list"),
    path("ways-to-travel/<slug:slug>/", views.way_detail, name="way_detail"),
    path("journeys/<slug:slug>/", views.journey_detail, name="journey_detail"),
    path("faqs/", views.faqs, name="faqs"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
]
