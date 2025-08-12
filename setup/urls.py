"""
URL configuration for setup project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from app.views import entrar, cadastrar, index, detalhes, adicionar_aluno, adicionar_debito, zerar_debito, editar_aluno, excluir_aluno, adicionar_produto, ver_produtos, excluir_produto, editar_produto, get_produto_preco

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', entrar, name='entrar'),
    path('cadastrar/', cadastrar, name='cadastrar'),
    path('index/', index, name='index'),
    path('detalhes/<id>', detalhes, name='detalhes'),
    path('adicionar/', adicionar_aluno, name='adicionar'),
    path('adicionar_debito/<id>', adicionar_debito, name='adicionar_debito'),
    path('zerar_debito/<id>', zerar_debito, name='zerar_debito'),
    path('editar_aluno/<id>', editar_aluno, name='editar_aluno'),
    path('excluir_aluno/<id>', excluir_aluno, name='excluir_aluno'),
    path('adicionar_produto/', adicionar_produto, name='adicionar_produto'),
    path('ver_produtos/', ver_produtos, name='ver_produtos'),
    path('excluir_produto/<id>/', excluir_produto, name='excluir_produto'),
    path('editar_produto/<id>/', editar_produto, name='editar_produto'),
    path('api/produto/<int:produto_id>/preco/', get_produto_preco, name='get_produto_preco'),
]