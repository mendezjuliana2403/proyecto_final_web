from django.shortcuts import render
from .models import Receta, Categoria
from django.shortcuts import redirect
from .forms import RecetaForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from .forms import RecetaForm, RecetaIngredienteForm
from .models import RecetaIngrediente, Ingrediente
from .models import Fase, Paso
from .models import Paso
from .models import Favorito
from django.db.models import Q
from .models import Perfil
from django.contrib import messages
from django.http import HttpResponseForbidden
from .forms import PerfilForm

# Create your views here.


def lista_recetas(request):

    busqueda = request.GET.get('q')
    categoria = request.GET.get('categoria')

    recetas_lista = Receta.objects.all()

    if busqueda:

        recetas_lista = recetas_lista.filter(

            Q(nombre__icontains=busqueda)
            |
            Q(descripcion__icontains=busqueda)
            |
            Q(categorias__nombre__icontains=busqueda)
            |
            Q(recetaingrediente__ingrediente__nombre__icontains=busqueda)

        ).distinct()

    if categoria:

        recetas_lista = recetas_lista.filter(
            categorias__nombre=categoria
        )

    paginator = Paginator(recetas_lista, 6)

    page = request.GET.get('page')

    recetas = paginator.get_page(page)

    return render(

        request,

        'recetas/lista.html',

        {

            'recetas': recetas,
            'busqueda': busqueda,
            'categoria_seleccionada': categoria

        }

    )
    

@login_required
def crear_receta(request):

    if request.method == 'POST':

        receta_form = RecetaForm(
            request.POST,
            request.FILES
        )

        if receta_form.is_valid():

            receta = receta_form.save(commit=False)

            receta.usuario = request.user

            receta.save()

            receta_form.save_m2m()

            # =========================
            # INGREDIENTES
            # =========================

            ingredientes = request.POST.getlist('ingrediente[]')

            cantidades = request.POST.getlist('cantidad[]')

            unidades = request.POST.getlist('unidad[]')

            opcionales = request.POST.getlist('opcional[]')

            for i in range(len(ingredientes)):

                if ingredientes[i]:

                    ingrediente = Ingrediente.objects.get(
                        id=ingredientes[i]
                    )

                    opcional = False

                    if str(i) in opcionales:
                        opcional = True

                    RecetaIngrediente.objects.create(

                        receta=receta,

                        ingrediente=ingrediente,

                        cantidad=cantidades[i],

                        unidad=unidades[i],

                        opcional=opcional

                    )

            # =========================
            # FASES
            # =========================

            fases = request.POST.getlist('fase_nombre[]')

            for i in range(len(fases)):

                if fases[i].strip():

                    fase = Fase.objects.create(

                        receta=receta,

                        nombre=fases[i],

                        orden=i

                    )

                    pasos = request.POST.getlist(
                        f'paso_descripcion_{i}[]'
                    )

                    temporizadores = request.POST.getlist(
                        f'paso_temporizador_{i}[]'
                    )

                    for j in range(len(pasos)):

                        if pasos[j].strip():

                            Paso.objects.create(

                                fase=fase,

                                descripcion=pasos[j],

                                orden=j + 1,

                                temporizador=(
                                    temporizadores[j]
                                    if j < len(temporizadores)
                                    and temporizadores[j]
                                    else None
                                )

                            )

            messages.success(
                request,
                'Receta creada correctamente'
            )

            return redirect('lista_recetas')

    else:

        receta_form = RecetaForm()

        ingrediente_form = RecetaIngredienteForm()

    return render(request, 'recetas/crear.html', {

        'receta_form': receta_form,

        'ingrediente_form': ingrediente_form

    })
    
    
def registro(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('lista_recetas')
    else:
        form = UserCreationForm()

    return render(request, 'recetas/registro.html', {'form': form})



def editar_receta(request, receta_id):

    if not request.user.is_superuser:
        return HttpResponseForbidden(
            "No tienes permisos para editar recetas."
        )

    receta = get_object_or_404(
        Receta,
        id=receta_id
    )

    if request.method == 'POST':

        form = RecetaForm(
            request.POST,
            request.FILES,
            instance=receta
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Receta editada correctamente."
            )

            return redirect(
                'detalle_receta',
                receta.id
            )

    else:

        form = RecetaForm(instance=receta)

    return render(

        request,

        'recetas/editar.html',

        {
            'form': form,
            'receta': receta
        }

    )
    
    
def eliminar_receta(request, receta_id):

    if not request.user.is_superuser:
        return HttpResponseForbidden(
            "No tienes permisos para eliminar recetas."
        )

    receta = get_object_or_404(
        Receta,
        id=receta_id
    )

    if request.method == 'POST':

        receta.delete()

        messages.success(
            request,
            "Receta eliminada correctamente."
        )

        return redirect('lista_recetas')

    return render(

        request,

        'recetas/eliminar.html',

        {
            'receta': receta
        }

    )
    

def detalle_receta(request, id):

    receta = Receta.objects.get(id=id)

    categorias = receta.categorias.all()

    recetas_similares = Receta.objects.filter(
        categorias__in=categorias
    ).exclude(
        id=receta.id
    ).distinct()

    return render(
        request,
        'recetas/detalle.html',
        {
            'receta': receta,
            'recetas_similares': recetas_similares
        }
    )
    
    

@login_required
def perfil(request):

    perfil, creado = Perfil.objects.get_or_create(
        usuario=request.user
    )

    recetas_usuario = Receta.objects.filter(
        usuario=request.user
    )

    total_recetas = recetas_usuario.count()

    return render(
        request,
        'recetas/perfil.html',
        {
            'perfil': perfil,
            'total_recetas': total_recetas,
            'recetas_usuario': recetas_usuario
        }
    )
    
    

def cookies(request):

    return render(
        request,
        'recetas/cookies.html'
    )
    

def modo_cocina(request, id):

    receta = Receta.objects.get(id=id)

    fases = Fase.objects.filter(
        receta=receta
    ).order_by('orden')

    return render(
        request,
        'recetas/modo_cocina.html',
        {
            'receta': receta,
            'fases': fases
        }
    )
    
@login_required
def toggle_favorito(request, receta_id):

    receta = Receta.objects.get(
        id=receta_id
    )

    favorito = Favorito.objects.filter(

        usuario=request.user,

        receta=receta

    )

    if favorito.exists():

        favorito.delete()

        messages.info(
            request,
            'Receta eliminada de favoritos'
    )

    else:

        Favorito.objects.create(

            usuario=request.user,
            receta=receta

    )

    messages.success(
        request,
        'Receta agregada a favoritos'
    )

    return redirect(
        'detalle_receta',
        id=receta.id
    )
    
@login_required
def favoritos(request):

    favoritos = Favorito.objects.filter(

        usuario=request.user

    )

    return render(

        request,

        'recetas/favoritos.html',

        {

            'favoritos': favoritos

        }

    )
    
def privacidad(request):
    return render(
        request,
        'recetas/privacidad.html'
    )
    

@login_required
def editar_foto_perfil(request):

    perfil, created = Perfil.objects.get_or_create(
        usuario=request.user
    )

    if request.method == 'POST':

        form = PerfilForm(
            request.POST,
            request.FILES,
            instance=perfil
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Foto actualizada correctamente'
            )

            return redirect('perfil')

    else:

        form = PerfilForm(instance=perfil)

    return render(
        request,
        'recetas/editar_foto.html',
        {'form': form}
    )