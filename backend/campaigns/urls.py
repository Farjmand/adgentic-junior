from django.urls import path

from campaigns import views

urlpatterns = [
    path("", views.index),
    path("api/generate/", views.generate),
]
