from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('perfil', views.perfil, name='perfil'),
    path('config', views.config, name='config'),
    path('trilhas', views.trilhas, name='trilhas'),
    path('conteudos', views.conteudos, name='conteudos'),
    path('desafios', views.desafios, name='desafios'),
    path('ao-vivo', views.ao_vivo, name='ao_vivo'),
    path('insumos', views.insumos, name='insumos'),
    path('networking', views.networking, name='networking'),
]
