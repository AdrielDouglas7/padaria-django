from django.shortcuts import render, get_object_or_404
from .models import Categoria, Produto


def home(request):
    destaques = Produto.objects.filter(disponivel=True)[:3]
    return render(request, "loja/home.html", {"destaques": destaques})


def catalogo(request, categoria_id=None):
    categorias = Categoria.objects.all()
    produtos = Produto.objects.filter(disponivel=True)
    categoria_atual = None
    if categoria_id:
        categoria_atual = get_object_or_404(Categoria, id=categoria_id)
        produtos = produtos.filter(categoria=categoria_atual)
    return render(request, "loja/catalogo.html", {
        "produtos": produtos,
        "categorias": categorias,
        "categoria_atual": categoria_atual,
    })


def detalhe(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id, disponivel=True)
    return render(request, "loja/detalhe.html", {"produto": produto})