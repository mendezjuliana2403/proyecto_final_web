from django import forms
from .models import Receta
from .models import RecetaIngrediente
from .models import Perfil

class PerfilForm(forms.ModelForm):

    class Meta:

        model = Perfil

        fields = ['foto']
        
        
class RecetaForm(forms.ModelForm):

    class Meta:

        model = Receta

        fields = [
            'nombre',
            'descripcion',
            'pasos',
            'categorias',
            'tiempo_preparacion',
            'tiempo_total',
            'porciones',
            'notas',
            'imagen'
        ]

class RecetaIngredienteForm(forms.ModelForm):

    class Meta:

        model = RecetaIngrediente

        fields = [
            'ingrediente',
            'cantidad',
            'unidad',
            'opcional'
        ]