from django.contrib import admin
from .models import Produto, Encomenda, ItemEncomenda, Usuario

admin.site.register(Produto)

class ItemEncomendaInline(admin.TabularInline):
    model = ItemEncomenda
    extra = 0

@admin.register(Encomenda)
class EncomendaAdmin(admin.ModelAdmin):
    inlines = [ItemEncomendaInline]

