from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("catalogo/", views.catalogo, name="catalogo"),
    path("catalogo/<int:categoria_id>/", views.catalogo, name="catalogo_categoria"),
    path("produto/<int:produto_id>/", views.detalhe, name="detalhe"),
    path("carrinho/", views.ver_carrinho, name="carrinho"),
    path("carrinho/adicionar/<int:produto_id>/", views.adicionar_ao_carrinho, name="adicionar_ao_carrinho"),
    path("carrinho/remover/<int:produto_id>/", views.remover_do_carrinho, name="remover_do_carrinho"),
    path("pedido/finalizar/", views.finalizar_pedido, name="finalizar_pedido"),
    path("pedido/<int:pedido_id>/", views.pedido_confirmado, name="pedido_confirmado"),
]