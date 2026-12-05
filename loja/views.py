from decimal import Decimal
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from .forms import PedidoForm, CadastroForm
from .models import Categoria, Produto, Pedido, ItemPedido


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


def _itens_do_carrinho(request):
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
    return itens, total


def ver_carrinho(request):
    itens, total = _itens_do_carrinho(request)
    return render(request, "loja/carrinho.html", {"itens": itens, "total": total})


def finalizar_pedido(request):
    itens, total = _itens_do_carrinho(request)
    if not itens:
        return redirect("carrinho")
    if request.method == "POST":
        form = PedidoForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                pedido = form.save(commit=False)
                if request.user.is_authenticated:
                    pedido.cliente = request.user
                pedido.save()
            request.session["carrinho"] = {}
            request.session["ultimo_pedido"] = pedido.id
            return redirect("pedido_confirmado", pedido_id=pedido.id)
    else:
        form = PedidoForm()
    return render(request, "loja/finalizar.html", {"form": form, "itens": itens, "total": total})


def pedido_confirmado(request, pedido_id):
    pedido = get_object_or_404(Pedido, id=pedido_id)
    pode_ver = (
        request.user.is_staff
        or (pedido.cliente_id is not None and pedido.cliente_id == request.user.id)
        or request.session.get("ultimo_pedido") == pedido.id
    )
    if not pode_ver:
        raise Http404
    return render(request, "loja/pedido_confirmado.html", {"pedido": pedido})


def cadastro(request):
    if request.method == "POST":
        form = CadastroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            return redirect("home")
    else:
        form = CadastroForm()
    return render(request, "loja/cadastro.html", {"form": form})


@login_required
def meus_pedidos(request):
    pedidos = Pedido.objects.filter(cliente=request.user).order_by("-criado_em")
    return render(request, "loja/meus_pedidos.html", {"pedidos": pedidos})