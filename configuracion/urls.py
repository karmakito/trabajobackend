from django.contrib import admin
from django.urls import path, include
from monitoreo import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/registro/', views.registro, name='registro'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('', views.inicio, name='inicio'),
    path('historial/', views.listado, name='listado'),
    path('agregar/', views.agregar_dato, name='agregar'),
    path('reporte/<int:reporte_id>/estado/', views.cambiar_estado, name='cambiar_estado'),
    path('reporte/<int:reporte_id>/eliminar/', views.eliminar_reporte, name='eliminar_reporte'),
]