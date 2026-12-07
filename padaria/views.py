from datetime import timedelta

from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.utils import timezone

from .models import Encomenda, ItemEncomenda, Produto, Usuario


def index(request):
    produtos = list(Produto.objects.all().order_by("nome"))
    erros = {}
    valores = request.POST if request.method == "POST" else {}

    if request.method == "POST":
        nome = request.POST.get("nome", "").strip()
        email = request.POST.get("email", "").strip()
        telefone = request.POST.get("telefone", "").strip()
        quantidades = {}

        if not nome:
            erros["nome"] = "Informe seu nome"
        
        if not email or "@" not in email:
            erros["email"] = "Informe o e-mail"

        if not telefone:
            erros["telefone"] = "Informe o telefone."

        for produto in produtos:
            nome_campo = f"quantidade_{produto.pk}"
            valor = request.POST.get(nome_campo, "0").strip()

            try:
                quantidade = int(valor or "0")

                if quantidade < 0:
                    erros[nome_campo] = "A quantidade não pode ser negativa."

                elif quantidade > produto.quantidade:
                    erros[nome_campo] = f"Estoque isuficiente. Disponíveis: {produto.quantidade}."

            except ValueError:
                quantidade = 0
                erros[nome_campo] = "Informe uma quantidade inteira válida."

            quantidades[produto.pk] = quantidade

        if not any(quantidades.values()):
            erros["geral"] = "Escolha um produto"

        if email and Usuario.objects.filter(email=email).exclude(telefone=telefone).exists():
            erros["email"] = "Email já em uso."

        if telefone and Usuario.objects.filter(telefone=telefone).exclude(email=email).exists():
            erros["telefone"] = "O telefone é único"

        if not erros:
            try:
                with transaction.atomic():
                    usuario, criado = Usuario.objects.get_or_create(
                        email=email,
                        telefone=telefone,
                        defaults={"nome": nome},
                    )
                    if not criado:
                        usuario.nome = nome
                        usuario.save(update_fields=["nome"])

                    produtos_escolhidos = {
                        produto.pk: produto
                        for produto in Produto.objects.select_for_update().filter(
                            pk__in=[pk for pk, quantidade in quantidades.items() if quantidade]
                        )
                    }

                    for produto_id, quantidade in quantidades.items():
                        if quantidade and quantidade > produtos_escolhidos[produto_id].quantidade:
                            erros[f"quantidade_{produto_id}"] = "O estoque mudou. Revise a quantidade disponível."

                    if erros:
                        raise ValueError("Estoque insuficiente")

                    encomenda = Encomenda.objects.create(
                        usuario=usuario,
                        data_retirada=timezone.now() + timedelta(days=1),
                    )

                    itens = []

                    for produto_id, quantidade in quantidades.items():
                        if quantidade:
                            produto = produtos_escolhidos[produto_id]
                            produto.quantidade -= quantidade
                            produto.save(update_fields=["quantidade"])
                            itens.append(
                                ItemEncomenda(
                                    encomenda=encomenda,
                                    produto=produto,
                                    quantidade=quantidade,
                                )
                            )

                    ItemEncomenda.objects.bulk_create(itens)
                    return redirect("index")

            except ValueError:
                pass
            except IntegrityError:
                erros["geral"] = "Não foi possível registrar a encomenda. Confira os dados e tente novamente."

    for produto in produtos:
        produto.valor_quantidade = valores.get(f"quantidade_{produto.pk}", "0")
        produto.erro_quantidade = erros.get(f"quantidade_{produto.pk}")

    return render(
        request,
        "padaria/form_encomenda.html",
        {
            "produtos": produtos,
            "valores": valores,
            "erros": erros,
        },
    )
