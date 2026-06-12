from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Avg, Count
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Reporte, Medicion, Parametro, Alerta, Ubicacion, Fuente, Comentario
from .forms import ReporteForm, MedicionFormSet, ClavePGPForm, ComentarioForm
from .permisos import rol_requerido, rol_de
from .cifrado import cifrar_para, ErrorCifrado


def registro(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('agregar')
    else:
        form = UserCreationForm()
    return render(request, 'registration/registro.html', {'form': form})


def inicio(request):
    ultimo = Reporte.objects.select_related('ubicacion', 'fuente').first()
    total_reportes = Reporte.objects.count()
    total_alertas = Alerta.objects.count()

    # Datos para el mapa: una entrada por ubicacion con reportes
    puntos_mapa = []
    ubicaciones = (
        Ubicacion.objects
        .filter(reportes__isnull=False, latitud__isnull=False, longitud__isnull=False)
        .distinct()
    )
    for ubic in ubicaciones:
        ultimo_rep = (
            Reporte.objects
            .filter(ubicacion=ubic)
            .prefetch_related('mediciones__parametro', 'alertas')
            .first()
        )
        if not ultimo_rep:
            continue
        niveles_alerta = list(ultimo_rep.alertas.values_list('nivel', flat=True))
        if 'critico' in niveles_alerta:
            color = 'red'
        elif 'alto' in niveles_alerta or 'medio' in niveles_alerta:
            color = 'orange'
        else:
            color = 'green'

        puntos_mapa.append({
            'id': ubic.id,
            'nombre': ubic.nombre,
            'region': ubic.region,
            'lat': float(ubic.latitud),
            'lon': float(ubic.longitud),
            'color': color,
            'fecha': ultimo_rep.fecha_reporte.strftime('%d/%m/%Y %H:%M'),
            'fuente': ultimo_rep.fuente.get_tipo_display(),
            'mediciones': [
                {
                    'parametro': m.parametro.nombre,
                    'valor': float(m.valor),
                    'unidad': m.parametro.unidad,
                    'fuera_rango': m.fuera_de_rango,
                }
                for m in ultimo_rep.mediciones.all()
            ],
            'alertas': len(niveles_alerta),
        })

    contexto = {
        'mensaje': "AquaCheck: Monitoreo Hidrico Nacional",
        'ultimo': ultimo,
        'total_reportes': total_reportes,
        'total_alertas': total_alertas,
        'puntos_mapa': puntos_mapa,
    }
    return render(request, 'monitoreo/index.html', contexto)


def listado(request):
    reportes = (
        Reporte.objects
        .select_related('ubicacion', 'fuente', 'usuario')
        .prefetch_related('mediciones__parametro')
    )

    # Filtros (GET)
    f_region = request.GET.get('region', '').strip()
    f_fuente = request.GET.get('fuente', '').strip()
    f_estado = request.GET.get('estado', '').strip()
    f_desde = request.GET.get('desde', '').strip()
    f_hasta = request.GET.get('hasta', '').strip()

    if f_region:
        reportes = reportes.filter(ubicacion__region=f_region)
    if f_fuente:
        reportes = reportes.filter(fuente_id=f_fuente)
    if f_estado:
        reportes = reportes.filter(estado=f_estado)
    if f_desde:
        reportes = reportes.filter(fecha_reporte__date__gte=f_desde)
    if f_hasta:
        reportes = reportes.filter(fecha_reporte__date__lte=f_hasta)

    total = reportes.count()
    total_alertas = Alerta.objects.filter(reporte__in=reportes).count()

    promedio_ph = (
        Medicion.objects
        .filter(reporte__in=reportes, parametro__nombre__iexact='pH')
        .aggregate(p=Avg('valor'))['p']
    )
    promedio_ph = round(promedio_ph, 2) if promedio_ph is not None else None
    alerta_global = bool(promedio_ph and (promedio_ph < 6.5 or promedio_ph > 8.5))

    # Paginación (15 por página, conservando los filtros en los enlaces)
    paginador = Paginator(reportes, 15)
    pagina = paginador.get_page(request.GET.get('page'))

    params = request.GET.copy()
    params.pop('page', None)

    contexto = {
        'reportes': pagina,
        'pagina': pagina,
        'total': total,
        'total_alertas': total_alertas,
        'promedio_ph': promedio_ph,
        'alerta': alerta_global,
        'regiones': (
            Ubicacion.objects.exclude(region='')
            .values_list('region', flat=True).distinct().order_by('region')
        ),
        'fuentes': Fuente.objects.all(),
        'estados': Reporte.ESTADOS,
        'filtros': {'region': f_region, 'fuente': f_fuente, 'estado': f_estado,
                    'desde': f_desde, 'hasta': f_hasta},
        'querystring': params.urlencode(),
    }
    return render(request, 'monitoreo/listado.html', contexto)


@login_required
def agregar_dato(request):
    if request.method == 'POST':
        form = ReporteForm(request.POST)
        formset = MedicionFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                reporte = form.save(commit=False)
                reporte.usuario = request.user
                reporte.save()

                formset.instance = reporte
                mediciones = formset.save()

                for m in mediciones:
                    if m.parametro.limite_permitido is not None and m.valor > m.parametro.limite_permitido:
                        nivel = 'critico' if m.valor > m.parametro.limite_permitido * Decimal('1.5') else 'alto'
                        Alerta.objects.create(
                            reporte=reporte,
                            parametro=m.parametro,
                            valor_detectado=m.valor,
                            limite=m.parametro.limite_permitido,
                            nivel=nivel,
                        )

            return redirect('listado')
    else:
        form = ReporteForm(initial={'fecha_reporte': timezone.now().strftime('%Y-%m-%dT%H:%M')})
        formset = MedicionFormSet()

    return render(request, 'monitoreo/agregar.html', {'form': form, 'formset': formset})


@require_POST
@rol_requerido('inspector', 'admin')
def cambiar_estado(request, reporte_id):
    reporte = get_object_or_404(Reporte, pk=reporte_id)
    nuevo = request.POST.get('estado')
    if nuevo in dict(Reporte.ESTADOS):
        reporte.estado = nuevo
        reporte.save(update_fields=['estado'])
    return redirect('listado')


@require_POST
@rol_requerido('admin')
def eliminar_reporte(request, reporte_id):
    reporte = get_object_or_404(Reporte, pk=reporte_id)
    reporte.delete()
    return redirect('listado')


def dashboard(request):
    """Panel con gráficos agregados de la calidad del agua."""
    # Tendencia de pH (últimas 30 mediciones)
    mediciones_ph = (
        Medicion.objects
        .filter(parametro__nombre__iexact='pH')
        .select_related('reporte', 'reporte__ubicacion')
        .order_by('reporte__fecha_reporte')
    )
    ph_trend = [
        {'fecha': m.reporte.fecha_reporte.strftime('%d/%m'),
         'valor': float(m.valor),
         'lugar': m.reporte.ubicacion.nombre}
        for m in mediciones_ph
    ][-30:]

    por_region = list(
        Reporte.objects.exclude(ubicacion__region='')
        .values('ubicacion__region')
        .annotate(n=Count('id')).order_by('-n')[:10]
    )
    por_nivel = list(Alerta.objects.values('nivel').annotate(n=Count('id')).order_by('nivel'))
    por_estado = list(Reporte.objects.values('estado').annotate(n=Count('id')).order_by('estado'))

    contexto = {
        'total_reportes': Reporte.objects.count(),
        'total_alertas': Alerta.objects.count(),
        'total_ubicaciones': Ubicacion.objects.filter(reportes__isnull=False).distinct().count(),
        'datos': {
            'ph_trend': ph_trend,
            'por_region': [{'region': r['ubicacion__region'], 'n': r['n']} for r in por_region],
            'por_nivel': [{'nivel': a['nivel'], 'n': a['n']} for a in por_nivel],
            'por_estado': [{'estado': e['estado'], 'n': e['n']} for e in por_estado],
        },
    }
    return render(request, 'monitoreo/dashboard.html', contexto)


@login_required
def mi_clave(request):
    """El usuario pega su clave pública PGP (exportada desde Kleopatra)."""
    perfil = request.user.perfil
    if request.method == 'POST':
        form = ClavePGPForm(request.POST, instance=perfil)
        if form.is_valid():
            form.save()
            messages.success(request, 'Clave PGP guardada. Ya puedes recibir comentarios cifrados.')
            return redirect('mi_clave')
    else:
        form = ClavePGPForm(instance=perfil)
    return render(request, 'monitoreo/mi_clave.html', {'form': form, 'perfil': perfil})


def reporte_detalle(request, reporte_id):
    reporte = get_object_or_404(
        Reporte.objects.select_related('ubicacion', 'fuente', 'usuario'),
        pk=reporte_id,
    )
    comentarios = reporte.comentarios.select_related('usuario')
    puede_comentar = rol_de(request.user) in ('inspector', 'admin')
    return render(request, 'monitoreo/detalle.html', {
        'reporte': reporte,
        'comentarios': comentarios,
        'puede_comentar': puede_comentar,
        'form': ComentarioForm(),
    })


@require_POST
@rol_requerido('inspector', 'admin')
def agregar_comentario(request, reporte_id):
    reporte = get_object_or_404(Reporte, pk=reporte_id)
    form = ComentarioForm(request.POST)
    if not form.is_valid():
        return redirect('reporte_detalle', reporte_id=reporte.id)

    autor_reporte = reporte.usuario
    clave = getattr(getattr(autor_reporte, 'perfil', None), 'clave_publica_pgp', '')
    try:
        contenido_cifrado = cifrar_para(clave, form.cleaned_data['contenido'])
    except ErrorCifrado as e:
        messages.error(request, f'No se pudo cifrar el comentario: {e}')
        return redirect('reporte_detalle', reporte_id=reporte.id)

    Comentario.objects.create(reporte=reporte, usuario=request.user, contenido=contenido_cifrado)
    messages.success(request, 'Comentario cifrado y guardado. Solo el autor del reporte puede leerlo en Kleopatra.')
    return redirect('reporte_detalle', reporte_id=reporte.id)
