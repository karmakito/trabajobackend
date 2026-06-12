from django import forms
from django.forms import inlineformset_factory
from .models import Reporte, Medicion, Ubicacion, Perfil
from .cifrado import es_clave_valida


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


class ClavePGPForm(forms.ModelForm):
    class Meta:
        model = Perfil
        fields = ['clave_publica_pgp']
        widgets = {
            'clave_publica_pgp': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 12,
                'placeholder': '-----BEGIN PGP PUBLIC KEY BLOCK-----',
                'style': 'font-family: monospace; font-size: 0.8rem;',
            }),
        }
        labels = {'clave_publica_pgp': 'Tu clave pública OpenPGP'}

    def clean_clave_publica_pgp(self):
        clave = self.cleaned_data['clave_publica_pgp'].strip()
        if clave and not es_clave_valida(clave):
            raise forms.ValidationError('No es una clave pública PGP válida (debe poder cifrar).')
        return clave


class ComentarioForm(forms.Form):
    contenido = forms.CharField(
        label='Comentario (se cifrará para el autor del reporte)',
        widget=forms.Textarea(attrs={
            'class': 'form-control', 'rows': 3,
            'placeholder': 'Escribe la observación; se guardará cifrada con PGP.',
        }),
    )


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
