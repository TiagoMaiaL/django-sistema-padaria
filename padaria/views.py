from django.shortcuts import render
from django.http import HttpResponse
from .models import Produto

def index(request):
    produtos = Produto.objects.all()
    return render(
        request,
        "padaria/form_encomenda.html",
        {"produtos": produtos}
    )
