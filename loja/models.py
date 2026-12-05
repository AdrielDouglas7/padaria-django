from django.conf import settings
from decimal import Decimal
from django.db import models

class Categoria(models.Model):
    nome = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = "categorias"

    def __str__(self):
        return self.nome


class Produto(models.Model):
    categoria = models.ForeignKey(
        Categoria, on_delete=models.CASCADE, related_name="produtos"
    )
    nome = models.CharField(max_length=150)
    descricao = models.TextField(blank=True)
    preco = models.DecimalField(max_digits=8, decimal_places=2)
    disponivel = models.BooleanField(default=True)

    def __str__(self):
        return self.nome


class Pedido(models.Model):
    STATUS = [
        ("recebido", "Recebido"),
        ("preparando", "Em preparo"),
        ("pronto", "Pronto para retirada"),
        ("retirado", "Retirado"),
    ]
    nome_cliente = models.CharField(max_length=120)
    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="pedidos",
    )
    telefone = models.CharField(max_length=20)
    observacao = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default="recebido")
    criado_em = models.DateTimeField(auto_now_add=True)

    def total(self):
        return sum((item.subtotal() for item in self.itens.all()), Decimal("0"))

    def __str__(self):
        return f"Pedido #{self.id} - {self.nome_cliente}"


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="itens")
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT)
    quantidade = models.PositiveIntegerField(default=1)
    preco_unitario = models.DecimalField(max_digits=8, decimal_places=2)

    def subtotal(self):
        return self.preco_unitario * self.quantidade
