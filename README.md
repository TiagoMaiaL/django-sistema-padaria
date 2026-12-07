
## Sistema para encomendas - Pão Dourado

Projeto criado usando python 3.9.6, Django 4.2.30

Para rodar o projeto siga os seguintes passos:

- No terminal, rode o seguinte:
```
python manage.py makemigrations
python manage.py migrate

python manage.py createsuperuser

python manage.py runserver
```

- Para criar os produtos, acesse o admin (server url com path /admin) com o seu superuser, e entre em pedidos, no projeto padaria:
- As encomendas são exibidas também no admin, na aba encomendas:
- Para fazer encomendas, acesse o sistema com o path /padaria:

O front-end usa o CSS do bootstrap. O post do formulário é tratado em views.py, e o get retorna o template de formulário. O admin é customizado para carregar os modelos de Produto e Encomenda, em padaria/admin.py.
