from django.db import models


# Create your models here.

class Aluno(models.Model):
    nome = models.CharField(max_length=255)
    numero = models.CharField(max_length=255)
    turma = models.CharField(max_length=255)
    nome_responsavel = models.CharField(max_length=255)
    telefone_responsavel = models.CharField(max_length=255)
    limite_credito = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Limite de crédito (opcional)")
    tem_limite = models.BooleanField(default=False, help_text="Se o aluno tem limite de crédito")

    def __str__(self):
        return self.nome
    
    def get_debito_atual(self):
        """Retorna o débito atual do aluno (apenas débitos não pagos)"""
        return self.debito_set.filter(pago=False).aggregate(
            total=models.Sum('valor')
        )['total'] or 0
    
    def get_total_historico(self):
        """Retorna o total histórico de todos os débitos"""
        return self.debito_set.aggregate(
            total=models.Sum('valor')
        )['total'] or 0
    
    def pode_adicionar_debito(self, valor_novo_debito):
        """Verifica se pode adicionar um novo débito considerando o limite"""
        if not self.tem_limite:
            return True
        
        debito_atual = self.get_debito_atual()
        return (debito_atual + valor_novo_debito) <= self.limite_credito
    
class Debito(models.Model):
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE)
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    data = models.DateTimeField(auto_now_add=True)
    produtos = models.ManyToManyField('Produto', through='DebitoItem')
    pago = models.BooleanField(default=False, help_text="Se o débito foi pago/zerado")
    data_pagamento = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-data']  # Ordenar por data mais recente primeiro
    
    def __str__(self):
        status = "PAGO" if self.pago else "PENDENTE"
        return f"{self.aluno.nome} - R$ {self.valor} ({status})"
    
    def get_produtos_lista(self):
        """Retorna uma lista dos produtos incluídos neste débito"""
        return [f"{item.quantidade}x {item.produto.nome}" for item in self.debitoitem_set.all()]

class DebitoItem(models.Model):
    debito = models.ForeignKey(Debito, on_delete=models.CASCADE)
    produto = models.ForeignKey('Produto', on_delete=models.CASCADE)
    quantidade = models.PositiveIntegerField(default=1)
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        unique_together = ['debito', 'produto']
    
    def get_subtotal(self):
        return self.quantidade * self.preco_unitario

class Produto(models.Model):
    nome = models.CharField(max_length=200)
    preco = models.DecimalField(max_digits=10, decimal_places=2)
    ativo = models.BooleanField(default=True, help_text="Se o produto está disponível para venda")

    def __str__(self):
        return f"{self.nome} - R$ {self.preco}"
    
    class Meta:
        ordering = ['nome']