from django.urls import path

from demo import views

urlpatterns = [
    path("", views.index, name="index"),
    path("api/config", views.config, name="config"),
    path("api/voices", views.voices, name="voices"),
    path("api/start-call", views.start_call, name="start_call"),
]
