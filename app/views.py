from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum
from django.utils import timezone
import json

from .models import Aluno, Debito, Produto, DebitoItem

# Create your views here.

def entrar(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('index')
        else:
            messages.error(request, 'Usuário ou senha inválidos')
    return render(request, 'entrar.html')

def cadastrar(request):
    if request.method == 'POST':
        username = request.POST.get('username') 
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is None:
            User.objects.create_user(username=username, password=password)
            return redirect('entrar')
    return render(request, 'cadastrar.html')

@login_required
def index(request):
    alunos = Aluno.objects.all()
    for aluno in alunos:
        aluno.total_debito = aluno.get_debito_atual()  # Apenas débitos não pagos
    
    total_geral = sum(aluno.total_debito for aluno in alunos)
    
    return render(request, 'index.html', {
        'dados': alunos,
        'total_geral': total_geral
    })

def detalhes(request, id):
    dados = get_object_or_404(Aluno, id=id)
    total_debt = dados.get_debito_atual()  # Apenas débitos não pagos
    total_historico = dados.get_total_historico()  # Todo o histórico
    
    return render(request, 'detalhes.html', {
        'dados': dados, 
        'total_debt': total_debt,
        'total_historico': total_historico
    })

def adicionar_aluno(request):
    if request.method == 'POST':
        nome = request.POST['nome']
        numero = request.POST['numero']
        turma = request.POST['turma']
        nome_responsavel = request.POST['responsavel']
        telefone_responsavel = request.POST['telefone']
        tem_limite = request.POST.get('tem_limite') == 'on'
        limite_credito = request.POST.get('limite_credito') if tem_limite else None
        
        obj = Aluno(
            nome=nome, 
            numero=numero, 
            turma=turma, 
            nome_responsavel=nome_responsavel, 
            telefone_responsavel=telefone_responsavel,
            tem_limite=tem_limite,
            limite_credito=limite_credito
        )
        obj.save()
        messages.success(request, 'Aluno cadastrado com sucesso!')
        return redirect('index')
    return render(request, 'adicionar.html')

def adicionar_debito(request, id):
    aluno = get_object_or_404(Aluno, id=id)
    produtos = Produto.objects.filter(ativo=True)
    
    # Calcular disponível se tem limite
    disponivel = None
    if aluno.tem_limite:
        disponivel = aluno.limite_credito - aluno.get_debito_atual()
    
    if request.method == 'POST':
        try:
            produtos_selecionados = json.loads(request.POST.get('produtos_selecionados', '[]'))
            data = request.POST.get('data')
            
            if not produtos_selecionados:
                messages.error(request, 'Selecione pelo menos um produto!')
                return render(request, 'adicionar_debito.html', {
                    'aluno': aluno, 
                    'produtos': produtos,
                    'disponivel': disponivel
                })
            
            # Calcular valor total
            valor_total = 0
            for item in produtos_selecionados:
                produto = get_object_or_404(Produto, id=item['produto_id'])
                quantidade = int(item['quantidade'])
                # Usar o preço do produto no banco (mais confiável)
                subtotal = produto.preco * quantidade
                valor_total += subtotal
                print(f"DEBUG - Produto: {produto.nome}, Preço: {produto.preco}, Qtd: {quantidade}, Subtotal: {subtotal}")
            
            print(f"DEBUG - Valor total calculado: {valor_total}")
            
            # Verificar limite (validação adicional no backend)
            if aluno.tem_limite and not aluno.pode_adicionar_debito(valor_total):
                messages.warning(request, f'⚠️ Não é possível adicionar este débito! O aluno atingiu o limite de crédito de R$ {aluno.limite_credito:.2f}. Para continuar, é necessário quitar os débitos pendentes ou aumentar o limite.')
                return render(request, 'adicionar_debito.html', {
                    'aluno': aluno, 
                    'produtos': produtos,
                    'disponivel': disponivel
                })
            
            # Criar débito
            debito = Debito(aluno=aluno, valor=valor_total)
            if data:
                debito.data = data
            debito.save()
            
            # Criar itens do débito
            for item in produtos_selecionados:
                produto = get_object_or_404(Produto, id=item['produto_id'])
                DebitoItem.objects.create(
                    debito=debito,
                    produto=produto,
                    quantidade=item['quantidade'],
                    preco_unitario=produto.preco
                )
            
            messages.success(request, '✅ Débito adicionado com sucesso!')
            return redirect('detalhes', id=id)
            
        except Exception as e:
            messages.error(request, f'Erro ao adicionar débito: {str(e)}')
    
    return render(request, 'adicionar_debito.html', {
        'aluno': aluno, 
        'produtos': produtos,
        'disponivel': disponivel
    })

def zerar_debito(request, id):
    """Marca os débitos como pagos, mantendo o histórico"""
    dados = get_object_or_404(Aluno, id=id)
    debitos_pendentes = dados.debito_set.filter(pago=False)
    
    if debitos_pendentes.exists():
        debitos_pendentes.update(pago=True, data_pagamento=timezone.now())
        messages.success(request, 'Débitos zerados com sucesso! O histórico foi mantido.')
    else:
        messages.info(request, 'Não há débitos pendentes para zerar.')
    
    return redirect('detalhes', id=id)

def editar_aluno(request, id):
    dados = get_object_or_404(Aluno, id=id)
    if request.method == 'POST':
        dados.nome = request.POST['nome']
        dados.numero = request.POST['numero']
        dados.turma = request.POST['turma']
        dados.nome_responsavel = request.POST['responsavel']
        dados.telefone_responsavel = request.POST['telefone']
        dados.tem_limite = request.POST.get('tem_limite') == 'on'
        dados.limite_credito = request.POST.get('limite_credito') if dados.tem_limite else None
        dados.save()
        messages.success(request, 'Aluno atualizado com sucesso!')
        return redirect('index')
    return render(request, 'editar_aluno.html', {'dados': dados})

def excluir_aluno(request, id):
    dados = get_object_or_404(Aluno, id=id)
    dados.delete()
    messages.success(request, 'Aluno excluído com sucesso!')
    return redirect('index')

def adicionar_produto(request):
    if request.method == 'POST':
        nome = request.POST.get('nome')
        preco = request.POST.get('preco')
        produto = Produto(nome=nome, preco=preco)
        produto.save()
        messages.success(request, 'Produto cadastrado com sucesso!')
        return redirect('ver_produtos')
    return render(request, 'adicionar_produto.html')

def ver_produtos(request):
    dados = Produto.objects.all()
    return render(request, 'ver_produtos.html', {'dados': dados})

def excluir_produto(request, id):
    produto = get_object_or_404(Produto, id=id)
    produto.delete()
    messages.success(request, 'Produto excluído com sucesso!')
    return redirect('ver_produtos')

def editar_produto(request, id):
    dados = get_object_or_404(Produto, id=id)
    if request.method == 'POST':
        dados.nome = request.POST['nome']
        dados.preco = request.POST['preco']
        dados.save()
@login_required
def get_produto_preco(request, produto_id):
    """API endpoint para obter o preço de um produto"""
    try:
        produto = get_object_or_404(Produto, id=produto_id)
        return JsonResponse({
            'success': True,
            'preco': float(produto.preco),
            'nome': produto.nome
        })
    except:
        return JsonResponse({
            'success': False,
            'error': 'Produto não encontrado'
        })

