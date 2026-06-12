from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from monitoreo import views
from monitoreo import api

router = DefaultRouter()
router.register('reportes', api.ReporteViewSet)
router.register('mediciones', api.MedicionViewSet)
router.register('ubicaciones', api.UbicacionViewSet)
router.register('parametros', api.ParametroViewSet)
router.register('alertas', api.AlertaViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('accounts/registro/', views.registro, name='registro'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('', views.inicio, name='inicio'),
    path('panel/', views.dashboard, name='dashboard'),
    path('historial/', views.listado, name='listado'),
    path('agregar/', views.agregar_dato, name='agregar'),
    path('reporte/<int:reporte_id>/', views.reporte_detalle, name='reporte_detalle'),
    path('reporte/<int:reporte_id>/estado/', views.cambiar_estado, name='cambiar_estado'),
    path('reporte/<int:reporte_id>/eliminar/', views.eliminar_reporte, name='eliminar_reporte'),
    path('reporte/<int:reporte_id>/comentar/', views.agregar_comentario, name='agregar_comentario'),
    path('mi-clave/', views.mi_clave, name='mi_clave'),
]