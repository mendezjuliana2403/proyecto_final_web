from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_recetas, name='lista_recetas'),
    path('crear/', views.crear_receta, name='crear_receta'),
    path('registro/', views.registro, name='registro'),
    path('editar/<int:receta_id>/', views.editar_receta, name='editar_receta'),
    path('eliminar/<int:receta_id>/', views.eliminar_receta, name='eliminar_receta'),
    path('detalle/<int:id>/', views.detalle_receta, name='detalle_receta'),
    path('perfil/', views.perfil, name='perfil'),
    path('favoritos/', views.favoritos, name='favoritos'),
    path('privacidad/', views.privacidad, name='privacidad'),
    path('cookies/', views.cookies, name='cookies'),
    path('modo-cocina/<int:id>/', views.modo_cocina,name='modo_cocina'),
    path('favorito/<int:receta_id>/', views.toggle_favorito, name='toggle_favorito'),
    path('editar-foto/', views.editar_foto_perfil, name='editar_foto_perfil'),
]