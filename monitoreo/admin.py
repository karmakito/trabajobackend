from django.contrib import admin
from .models import (
    Rol, Perfil, Ubicacion, Fuente, Parametro,
    Reporte, Medicion, Comentario, Alerta,
)


@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'descripcion')
    search_fields = ('nombre',)


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'rol', 'estado', 'fecha_creacion')
    list_filter = ('rol', 'estado')
    search_fields = ('usuario__username',)


@admin.register(Ubicacion)
class UbicacionAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'region', 'latitud', 'longitud')
    list_filter = ('region',)
    search_fields = ('nombre', 'region')


@admin.register(Fuente)
class FuenteAdmin(admin.ModelAdmin):
    list_display = ('id', 'tipo', 'descripcion')
    list_filter = ('tipo',)


@admin.register(Parametro)
class ParametroAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'unidad', 'limite_permitido')
    search_fields = ('nombre',)


class MedicionInline(admin.TabularInline):
    model = Medicion
    extra = 1


class ComentarioInline(admin.TabularInline):
    model = Comentario
    extra = 0
    readonly_fields = ('fecha',)


class AlertaInline(admin.TabularInline):
    model = Alerta
    extra = 0
    readonly_fields = ('fecha',)


@admin.register(Reporte)
class ReporteAdmin(admin.ModelAdmin):
    list_display = ('id', 'ubicacion', 'fuente', 'usuario', 'estado', 'fecha_reporte')
    list_filter = ('estado', 'fuente', 'ubicacion__region')
    search_fields = ('ubicacion__nombre', 'descripcion')
    date_hierarchy = 'fecha_reporte'
    readonly_fields = ('fecha_creacion',)
    inlines = [MedicionInline, AlertaInline, ComentarioInline]
    list_per_page = 25


@admin.register(Medicion)
class MedicionAdmin(admin.ModelAdmin):
    list_display = ('id', 'reporte', 'parametro', 'valor', 'fuera_de_rango')
    list_filter = ('parametro',)


@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    list_display = ('id', 'reporte', 'usuario', 'fecha')
    readonly_fields = ('fecha',)


@admin.register(Alerta)
class AlertaAdmin(admin.ModelAdmin):
    list_display = ('id', 'reporte', 'parametro', 'valor_detectado', 'limite', 'nivel', 'fecha')
    list_filter = ('nivel', 'parametro')
    readonly_fields = ('fecha',)
