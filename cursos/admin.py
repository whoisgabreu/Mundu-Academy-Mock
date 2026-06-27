from django.contrib import admin
from .models import Curso, Modulo, ProgressoModulo, Trilha, TrilhaModulo, Desafio, ProgressoDesafio


class TrilhaModuloInline(admin.TabularInline):
    model = TrilhaModulo
    extra = 1
    fields = ['modulo', 'ordem', 'bloqueado', 'prerequisito']


@admin.register(Modulo)
class ModuloAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'nivel', 'total_aulas', 'duracao_total', 'xp_total', 'tem_certificado']
    list_filter = ['nivel', 'tem_certificado']
    search_fields = ['titulo', 'descricao']


@admin.register(Trilha)
class TrilhaAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'area', 'nivel', 'objetivo', 'xp_total', 'tem_certificado']
    list_filter = ['area', 'objetivo', 'tem_certificado']
    search_fields = ['titulo', 'descricao']
    inlines = [TrilhaModuloInline]


@admin.register(Desafio)
class DesafioAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'tipo', 'xp', 'meta', 'icon', 'ativo']
    list_filter = ['tipo', 'ativo']
    search_fields = ['titulo']


@admin.register(ProgressoModulo)
class ProgressoModuloAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'modulo', 'progresso', 'data_inicio']
    list_filter = ['progresso']
    search_fields = ['usuario__username', 'modulo__titulo']


@admin.register(ProgressoDesafio)
class ProgressoDesafioAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'desafio', 'progresso', 'data_atualizacao']
    search_fields = ['usuario__username', 'desafio__titulo']


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'instrutor', 'progresso']
    search_fields = ['titulo', 'instrutor']
