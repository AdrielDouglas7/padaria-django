from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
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


@require_POST
def adicionar_ao_carrinho(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id, disponivel=True)
    carrinho = request.session.get("carrinho", {})
    chave = str(produto.id)
    carrinho[chave] = carrinho.get(chave, 0) + 1
    request.session["carrinho"] = carrinho
    return redirect("carrinho")


@require_POST
def remover_do_carrinho(request, produto_id):
    carrinho = request.session.get("carrinho", {})
    carrinho.pop(str(produto_id), None)
    request.session["carrinho"] = carrinho
    return redirect("carrinho")


def ver_carrinho(request):
    carrinho = request.session.get("carrinho", {})
    itens = []
    for produto_id, quantidade in carrinho.items():
        produto = Produto.objects.filter(id=produto_id).first()
        if produto:
            itens.append({
                "produto": produto,
                "quantidade": quantidade,
                "subtotal": produto.preco * quantidade,
            })
    total = sum((item["subtotal"] for item in itens), Decimal("0"))
    return render(request, "loja/carrinho.html", {"itens": itens, "total": total})