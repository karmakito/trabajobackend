from django import forms
from django.forms import inlineformset_factory
from .models import Reporte, Medicion, Ubicacion


class ReporteForm(forms.ModelForm):
    class Meta:
        model = Reporte
        fields = ['ubicacion', 'fuente', 'fecha_reporte', 'descripcion']
        widgets = {
            'ubicacion': forms.Select(attrs={'class': 'form-select'}),
            'fuente': forms.Select(attrs={'class': 'form-select'}),
            'fecha_reporte': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Observaciones generales del reporte (opcional)'}),
        }


class UbicacionRapidaForm(forms.ModelForm):
    """Formulario simple para crear una ubicacion sobre la marcha."""
    class Meta:
        model = Ubicacion
        fields = ['nombre', 'region', 'latitud', 'longitud']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Puente Alto'}),
            'region': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Metropolitana'}),
            'latitud': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0000001'}),
            'longitud': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0000001'}),
        }


MedicionFormSet = inlineformset_factory(
    parent_model=Reporte,
    model=Medicion,
    fields=['parametro', 'valor', 'observacion'],
    extra=2,
    can_delete=False,
    widgets={
        'parametro': forms.Select(attrs={'class': 'form-select'}),
        'valor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        'observacion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Opcional'}),
    },
)
