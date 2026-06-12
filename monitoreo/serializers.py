from rest_framework import serializers

from .models import Ubicacion, Fuente, Parametro, Reporte, Medicion, Alerta


class UbicacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ubicacion
        fields = ['id', 'nombre', 'region', 'latitud', 'longitud']


class FuenteSerializer(serializers.ModelSerializer):
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)

    class Meta:
        model = Fuente
        fields = ['id', 'tipo', 'tipo_display']


class ParametroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Parametro
        fields = ['id', 'nombre', 'unidad', 'limite_permitido']


class MedicionSerializer(serializers.ModelSerializer):
    parametro = serializers.CharField(source='parametro.nombre', read_only=True)
    unidad = serializers.CharField(source='parametro.unidad', read_only=True)
    fuera_de_rango = serializers.BooleanField(read_only=True)

    class Meta:
        model = Medicion
        fields = ['id', 'parametro', 'unidad', 'valor', 'fuera_de_rango', 'observacion']


class ReporteSerializer(serializers.ModelSerializer):
    ubicacion = UbicacionSerializer(read_only=True)
    fuente = serializers.CharField(source='fuente.get_tipo_display', read_only=True)
    usuario = serializers.CharField(source='usuario.username', read_only=True, default=None)
    mediciones = MedicionSerializer(many=True, read_only=True)

    class Meta:
        model = Reporte
        fields = ['id', 'ubicacion', 'fuente', 'usuario', 'fecha_reporte',
                  'estado', 'descripcion', 'mediciones']


class AlertaSerializer(serializers.ModelSerializer):
    parametro = serializers.CharField(source='parametro.nombre', read_only=True)

    class Meta:
        model = Alerta
        fields = ['id', 'reporte', 'parametro', 'valor_detectado', 'limite', 'nivel', 'fecha']
