from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
# Create your models here.


class Categoria(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Ingrediente(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Receta(models.Model):
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    pasos = models.TextField(blank=True, default="")
    usuario = models.ForeignKey(User, on_delete=models.CASCADE) #Relación 1 a muchos.
    #Una receta pertenece a un usuario
    #Si el ususario se elimina, se eliminan sus recetas.

    categorias = models.ManyToManyField(Categoria)#Una receta puede tener muchas categorias
    ingredientes = models.ManyToManyField(Ingrediente, through='RecetaIngrediente')
    
    imagen = models.ImageField(upload_to='recetas/', null=True, blank=True)
    
    tiempo_preparacion = models.IntegerField(help_text="Minutos")
    tiempo_total = models.IntegerField(help_text="Minutos")
    porciones = models.IntegerField(default=1)
    notas = models.TextField(blank=True)
    

    def __str__(self):
        return self.nombre
    
class Fase(models.Model):

    receta = models.ForeignKey(
        Receta,
        on_delete=models.CASCADE
    )

    nombre = models.CharField(max_length=100)

    orden = models.IntegerField(default=0)

    def __str__(self):

        return self.nombre
    
    
class Paso(models.Model):

    fase = models.ForeignKey(
        Fase,
        on_delete=models.CASCADE
    )

    descripcion = models.TextField()

    orden = models.IntegerField(default=0)
    
    temporizador = models.IntegerField(
    null=True,
    blank=True
    )

    def __str__(self):

        return f"Paso {self.orden}"
    

class RecetaIngrediente(models.Model):
    receta = models.ForeignKey(Receta, on_delete=models.CASCADE)
    ingrediente = models.ForeignKey(Ingrediente, on_delete=models.CASCADE)

    cantidad = models.FloatField()
    unidad = models.CharField(max_length=50)

    opcional = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.ingrediente.nombre}"
    
    
    
class Favorito(models.Model):

    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    receta = models.ForeignKey(
        'Receta',
        on_delete=models.CASCADE
    )

    class Meta:

        unique_together = (
            'usuario',
            'receta'
        )

    def __str__(self):

        return f"{self.usuario} - {self.receta}"
    
class Perfil(models.Model):

    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    foto = models.ImageField(
        upload_to='perfiles/',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.usuario.username
    
@receiver(post_save, sender=User)
def crear_perfil(sender, instance, created, **kwargs):

    if created:

        Perfil.objects.create(
            usuario=instance
        )