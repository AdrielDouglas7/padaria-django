from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("catalogo/", views.catalogo, name="catalogo"),
    path("catalogo/<int:categoria_id>/", views.catalogo, name="catalogo_categoria"),
]