from django.db import models

class Usuario(models.Model):
    nome = models.CharField(max_length = 120)
    email = models.EmailField(unique = True)
    telefone = models.CharField(unique = True, max_length = 20)

class Produto(models.Model):
    nome = models.CharField(max_length = 120)
    quantidade = models.PositiveIntegerField()

class StatusEncomenda(models.TextChoices):
    RECEBIDA = "recebida", "Recebida"
    RETIRADA = "retirada", "Retirada"

class Encomenda(models.Model):
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        related_name="encomendas"
    )
    data_retirada = models.DateTimeField("Data de retirada")
    status = models.CharField(
        max_length = 20, 
        choices = StatusEncomenda.choices,
        default = StatusEncomenda.RECEBIDA
    )

    
class ItemEncomenda(models.Model):
    encomenda = models.ForeignKey(
        Encomenda,
        on_delete=models.PROTECT,
        related_name="ItemEncomenda"
    )
    quantidade = models.PositiveIntegerField()

