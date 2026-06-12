"""API REST de solo lectura sobre los datos hídricos."""
from rest_framework import viewsets, filters

from .models import Ubicacion, Fuente, Parametro, Reporte, Medicion, Alerta
from .serializers import (
    UbicacionSerializer, FuenteSerializer, ParametroSerializer,
    ReporteSerializer, MedicionSerializer, AlertaSerializer,
)


class ReporteViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = (
        Reporte.objects
        .select_related('ubicacion', 'fuente', 'usuario')
        .prefetch_related('mediciones__parametro')
        .all()
    )
    serializer_class = ReporteSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['ubicacion__nombre', 'ubicacion__region']
    ordering_fields = ['fecha_reporte', 'estado']

    def get_queryset(self):
        qs = super().get_queryset()
        region = self.request.query_params.get('region')
        estado = self.request.query_params.get('estado')
        if region:
            qs = qs.filter(ubicacion__region=region)
        if estado:
            qs = qs.filter(estado=estado)
        return qs


class MedicionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Medicion.objects.select_related('parametro', 'reporte').order_by('id')
    serializer_class = MedicionSerializer


class UbicacionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Ubicacion.objects.order_by('nombre')
    serializer_class = UbicacionSerializer


class ParametroViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Parametro.objects.order_by('id')
    serializer_class = ParametroSerializer


class AlertaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Alerta.objects.select_related('parametro').all()
    serializer_class = AlertaSerializer
