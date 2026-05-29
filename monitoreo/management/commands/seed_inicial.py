from django.core.management.base import BaseCommand
from monitoreo.models import Rol, Parametro, Fuente, Ubicacion


class Command(BaseCommand):
    help = "Carga datos iniciales: roles, parametros, fuentes y ubicaciones de ejemplo."

    def handle(self, *args, **opts):
        roles = [
            ('admin', 'Administrador del sistema'),
            ('inspector', 'Inspector que revisa reportes'),
            ('ciudadano', 'Usuario comun que envia reportes'),
        ]
        for nombre, desc in roles:
            Rol.objects.get_or_create(nombre=nombre, defaults={'descripcion': desc})

        parametros = [
            ('pH', 'unidad', 8.5, 'Nivel de acidez/alcalinidad. Rango seguro 6.5-8.5'),
            ('Cloro libre', 'mg/L', 2.0, 'Cloro residual en agua tratada'),
            ('Turbidez', 'NTU', 5.0, 'Claridad del agua'),
            ('Nitratos', 'mg/L', 50.0, 'Indicador de contaminacion agricola'),
            # Minerales y metales (mg/L)
            ('Cobre', 'mg/L', 2.0, 'Esencial pero toxico en exceso. Sabor metalico sobre 1 mg/L'),
            ('Magnesio', 'mg/L', 125.0, 'Causa dureza del agua. Niveles altos dan sabor amargo'),
            ('Zinc', 'mg/L', 3.0, 'Esencial pero da sabor astringente sobre 5 mg/L'),
            ('Hierro', 'mg/L', 0.3, 'Mancha ropa y sanitarios. Sabor metalico sobre 0.3 mg/L'),
            ('Plomo', 'mg/L', 0.01, 'Metal pesado neurotoxico. No tiene umbral seguro'),
            ('Arsenico', 'mg/L', 0.01, 'Cancerigeno. Limite OMS y norma chilena NCh 409'),
            ('Mercurio', 'mg/L', 0.001, 'Neurotoxico. Bioacumulable en organismos acuaticos'),
            ('Cadmio', 'mg/L', 0.003, 'Cancerigeno. Daño renal cronico'),
            ('Cromo hexavalente', 'mg/L', 0.05, 'Cancerigeno. Origen industrial'),
        ]
        for nombre, unidad, limite, desc in parametros:
            Parametro.objects.get_or_create(
                nombre=nombre,
                defaults={'unidad': unidad, 'limite_permitido': limite, 'descripcion': desc},
            )

        fuentes = ['rio', 'pozo', 'lago', 'grifo', 'estanque', 'otro']
        for tipo in fuentes:
            Fuente.objects.get_or_create(tipo=tipo)

        ubicaciones = [
            # Norte
            ('Arica', 'Arica y Parinacota', -18.4783, -70.3126),
            ('Iquique', 'Tarapaca', -20.2208, -70.1431),
            ('Calama', 'Antofagasta', -22.4667, -68.9333),
            ('Antofagasta', 'Antofagasta', -23.6509, -70.3975),
            ('Copiapo', 'Atacama', -27.3667, -70.3333),
            ('La Serena', 'Coquimbo', -29.9027, -71.2519),
            ('Ovalle', 'Coquimbo', -30.6017, -71.1989),
            # Centro
            ('Valparaiso', 'Valparaiso', -33.0472, -71.6127),
            ('Vina del Mar', 'Valparaiso', -33.0245, -71.5518),
            ('Santiago Centro', 'Metropolitana', -33.4489, -70.6693),
            ('Puente Alto', 'Metropolitana', -33.6111, -70.5750),
            ('Maipu', 'Metropolitana', -33.5111, -70.7581),
            ('Rancagua', 'OHiggins', -34.1701, -70.7406),
            ('Talca', 'Maule', -35.4264, -71.6554),
            # Sur
            ('Chillan', 'Nuble', -36.6066, -72.1034),
            ('Concepcion', 'Biobio', -36.8270, -73.0498),
            ('Los Angeles', 'Biobio', -37.4707, -72.3540),
            ('Temuco', 'Araucania', -38.7359, -72.5904),
            ('Valdivia', 'Los Rios', -39.8142, -73.2459),
            ('Osorno', 'Los Lagos', -40.5723, -73.1340),
            ('Puerto Montt', 'Los Lagos', -41.4693, -72.9424),
            ('Castro', 'Los Lagos', -42.4827, -73.7625),
            # Patagonia
            ('Coyhaique', 'Aysen', -45.5752, -72.0662),
            ('Punta Arenas', 'Magallanes', -53.1638, -70.9171),
        ]
        for nombre, region, lat, lon in ubicaciones:
            Ubicacion.objects.get_or_create(
                nombre=nombre,
                defaults={'region': region, 'latitud': lat, 'longitud': lon},
            )

        self.stdout.write(self.style.SUCCESS("Seed completado: roles, parametros, fuentes y ubicaciones."))
