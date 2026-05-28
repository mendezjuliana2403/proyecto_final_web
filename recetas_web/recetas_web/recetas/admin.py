from django.contrib import admin
from .models import Receta, Categoria, Ingrediente
from .models import RecetaIngrediente
from .models import Fase, Paso
from .models import Favorito
from .models import Perfil

# Register your models here.

admin.site.register(Receta)
admin.site.register(Categoria)
admin.site.register(Ingrediente)
admin.site.register(RecetaIngrediente)
admin.site.register(Fase)
admin.site.register(Paso)
admin.site.register(Favorito)
admin.site.register(Perfil)