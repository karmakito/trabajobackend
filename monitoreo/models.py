from django.db import models
from django.conf import settings


class Rol(models.Model):
    nombre = models.CharField(max_length=50)
    descripcion = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = 'roles'
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'

    def __str__(self):
        return self.nombre


class Perfil(models.Model):
    """Datos extra del usuario (rol, estado). El login lo sigue manejando auth_user."""
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='perfil')
    rol = models.ForeignKey(Rol, on_delete=models.SET_NULL, null=True, blank=True)
    estado = models.CharField(max_length=50, default='activo')
    clave_publica_pgp = models.TextField(blank=True, help_text='Clave pública OpenPGP exportada desde Kleopatra (ASCII armor).')
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'perfiles'

    def __str__(self):
        return f"Perfil de {self.usuario.username}"


class Ubicacion(models.Model):
    nombre = models.CharField(max_length=150)
    latitud = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitud = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    descripcion = models.TextField(blank=True)
    region = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'ubicaciones'

    def __str__(self):
        return self.nombre


class Fuente(models.Model):
    TIPOS = [
        ('rio', 'Rio'),
        ('pozo', 'Pozo'),
        ('lago', 'Lago'),
        ('grifo', 'Grifo / Red'),
        ('estanque', 'Estanque'),
        ('otro', 'Otro'),
    ]
    tipo = models.CharField(max_length=100, choices=TIPOS)
    descripcion = models.TextField(blank=True)

    class Meta:
        db_table = 'fuentes'

    def __str__(self):
        return self.get_tipo_display()


class Parametro(models.Model):
    nombre = models.CharField(max_length=100)
    unidad = models.CharField(max_length=50, blank=True)
    limite_permitido = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    descripcion = models.TextField(blank=True)

    class Meta:
        db_table = 'parametros'

    def __str__(self):
        return f"{self.nombre} ({self.unidad})" if self.unidad else self.nombre


class Reporte(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('revisado', 'Revisado'),
        ('descartado', 'Descartado'),
    ]
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='reportes')
    ubicacion = models.ForeignKey(Ubicacion, on_delete=models.PROTECT, related_name='reportes')
    fuente = models.ForeignKey(Fuente, on_delete=models.PROTECT, related_name='reportes')
    fecha_reporte = models.DateTimeField()
    descripcion = models.TextField(blank=True)
    estado = models.CharField(max_length=50, choices=ESTADOS, default='pendiente')
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'reportes'
        ordering = ['-fecha_reporte']

    def __str__(self):
        return f"Reporte #{self.id} - {self.ubicacion}"


class Medicion(models.Model):
    reporte = models.ForeignKey(Reporte, on_delete=models.CASCADE, related_name='mediciones')
    parametro = models.ForeignKey(Parametro, on_delete=models.PROTECT)
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    observacion = models.TextField(blank=True)

    class Meta:
        db_table = 'mediciones'

    def __str__(self):
        return f"{self.parametro.nombre}: {self.valor}"

    @property
    def fuera_de_rango(self):
        if self.parametro.limite_permitido is None:
            return False
        return self.valor > self.parametro.limite_permitido


class Comentario(models.Model):
    reporte = models.ForeignKey(Reporte, on_delete=models.CASCADE, related_name='comentarios')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    contenido = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'comentarios'
        ordering = ['-fecha']


class Alerta(models.Model):
    NIVELES = [
        ('bajo', 'Bajo'),
        ('medio', 'Medio'),
        ('alto', 'Alto'),
        ('critico', 'Critico'),
    ]
    reporte = models.ForeignKey(Reporte, on_delete=models.CASCADE, related_name='alertas')
    parametro = models.ForeignKey(Parametro, on_delete=models.PROTECT)
    valor_detectado = models.DecimalField(max_digits=10, decimal_places=2)
    limite = models.DecimalField(max_digits=10, decimal_places=2)
    nivel = models.CharField(max_length=50, choices=NIVELES)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'alertas'
        ordering = ['-fecha']
