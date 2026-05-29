import sqlite3
from datetime import datetime
from pathlib import Path

from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.timezone import is_naive, make_aware

from monitoreo.models import Reporte, Medicion, Parametro, Ubicacion, Fuente, Alerta


class Command(BaseCommand):
    help = "Migra los registros del antiguo db.sqlite3 (RegistroAgua) al nuevo schema MySQL."

    def add_arguments(self, parser):
        parser.add_argument('--sqlite', default='db.sqlite3', help='Ruta al archivo SQLite antiguo')

    def handle(self, *args, **opts):
        ruta = Path(opts['sqlite'])
        if not ruta.exists():
            self.stdout.write(self.style.ERROR(f"No se encuentra {ruta}. Aborto."))
            return

        try:
            param_ph = Parametro.objects.get(nombre__iexact='pH')
            param_metales = Parametro.objects.get(nombre__iexact='Plomo')
        except Parametro.DoesNotExist:
            self.stdout.write(self.style.ERROR("Faltan parametros base. Corre primero 'python manage.py seed_inicial'."))
            return

        fuente_default, _ = Fuente.objects.get_or_create(tipo='otro')

        conn = sqlite3.connect(ruta)
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT comuna, ph, tiene_metales, fecha_registro FROM monitoreo_registroagua").fetchall()
        conn.close()

        creados = 0
        for r in rows:
            ubicacion, _ = Ubicacion.objects.get_or_create(
                nombre=r['comuna'],
                defaults={'region': 'desconocida'},
            )

            try:
                fecha = datetime.fromisoformat(r['fecha_registro'])
            except Exception:
                fecha = timezone.now()
            if is_naive(fecha):
                fecha = make_aware(fecha)

            reporte = Reporte.objects.create(
                usuario=None,
                ubicacion=ubicacion,
                fuente=fuente_default,
                fecha_reporte=fecha,
                descripcion='Migrado desde SQLite (RegistroAgua)',
                estado='revisado',
            )

            Medicion.objects.create(
                reporte=reporte,
                parametro=param_ph,
                valor=r['ph'],
                observacion='Migrado',
            )
            if param_ph.limite_permitido is not None and (r['ph'] < 6.5 or r['ph'] > 8.5):
                Alerta.objects.create(
                    reporte=reporte,
                    parametro=param_ph,
                    valor_detectado=r['ph'],
                    limite=param_ph.limite_permitido,
                    nivel='alto',
                )

            if r['tiene_metales']:
                Medicion.objects.create(
                    reporte=reporte,
                    parametro=param_metales,
                    valor=param_metales.limite_permitido or 0,
                    observacion='Detectado en migracion (valor estimado)',
                )

            creados += 1

        self.stdout.write(self.style.SUCCESS(f"Migrados {creados} registros del SQLite al nuevo schema."))
