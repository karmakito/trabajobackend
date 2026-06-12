import warnings

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Rol, Perfil, Ubicacion, Fuente, Reporte, Comentario
from .permisos import rol_de
from .cifrado import cifrar_para, es_clave_valida


def _generar_par_pgp():
    """Genera un par de claves OpenPGP (primaria de firma + subclave de cifrado)."""
    import pgpy
    from pgpy.constants import (
        PubKeyAlgorithm, KeyFlags, HashAlgorithm,
        SymmetricKeyAlgorithm, CompressionAlgorithm,
    )
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        key = pgpy.PGPKey.new(PubKeyAlgorithm.RSAEncryptOrSign, 2048)
        uid = pgpy.PGPUID.new('Test', email='t@aquacheck.cl')
        key.add_uid(uid, usage={KeyFlags.Sign}, hashes=[HashAlgorithm.SHA256],
                    ciphers=[SymmetricKeyAlgorithm.AES256], compression=[CompressionAlgorithm.ZLIB])
        sub = pgpy.PGPKey.new(PubKeyAlgorithm.RSAEncryptOrSign, 2048)
        key.add_subkey(sub, usage={KeyFlags.EncryptCommunications})
    return key, str(key.pubkey)


class RolesTest(TestCase):
    def test_signal_crea_perfil_ciudadano(self):
        u = User.objects.create_user('juan', password='x')
        self.assertTrue(hasattr(u, 'perfil'))
        self.assertEqual(rol_de(u), 'ciudadano')

    def test_superusuario_es_admin(self):
        u = User.objects.create_superuser('jefe', password='x')
        self.assertEqual(rol_de(u), 'admin')

    def test_anonimo_sin_rol(self):
        from django.contrib.auth.models import AnonymousUser
        self.assertIsNone(rol_de(AnonymousUser()))


class PermisosTest(TestCase):
    def setUp(self):
        self.ubic = Ubicacion.objects.create(nombre='Test', region='Metropolitana')
        self.fuente = Fuente.objects.create(tipo='rio')
        self.reporte = Reporte.objects.create(
            ubicacion=self.ubic, fuente=self.fuente, fecha_reporte=timezone.now(),
        )
        self.ciudadano = User.objects.create_user('ciud', password='x')
        self.inspector = User.objects.create_user('insp', password='x')
        self.inspector.perfil.rol, _ = Rol.objects.get_or_create(nombre='inspector')
        self.inspector.perfil.save()

    def test_ciudadano_no_puede_cambiar_estado(self):
        c = Client()
        c.force_login(self.ciudadano)
        r = c.post(f'/reporte/{self.reporte.id}/estado/', {'estado': 'revisado'})
        self.assertEqual(r.status_code, 403)

    def test_inspector_si_puede_cambiar_estado(self):
        c = Client()
        c.force_login(self.inspector)
        r = c.post(f'/reporte/{self.reporte.id}/estado/', {'estado': 'revisado'})
        self.assertEqual(r.status_code, 302)
        self.reporte.refresh_from_db()
        self.assertEqual(self.reporte.estado, 'revisado')

    def test_ciudadano_no_puede_eliminar(self):
        c = Client()
        c.force_login(self.ciudadano)
        r = c.post(f'/reporte/{self.reporte.id}/eliminar/')
        self.assertEqual(r.status_code, 403)
        self.assertTrue(Reporte.objects.filter(id=self.reporte.id).exists())


class CifradoTest(TestCase):
    def test_cifrar_produce_mensaje_pgp(self):
        _, pub = _generar_par_pgp()
        cifrado = cifrar_para(pub, 'mensaje secreto')
        self.assertIn('BEGIN PGP MESSAGE', cifrado)

    def test_round_trip_descifra(self):
        import pgpy
        key, pub = _generar_par_pgp()
        cifrado = cifrar_para(pub, 'pH fuera de norma')
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            descifrado = key.decrypt(pgpy.PGPMessage.from_blob(cifrado)).message
        self.assertEqual(descifrado, 'pH fuera de norma')

    def test_clave_invalida(self):
        self.assertFalse(es_clave_valida('esto no es una clave'))


class ComentarioCifradoTest(TestCase):
    def test_inspector_comenta_y_se_cifra_para_autor(self):
        autor = User.objects.create_user('autor', password='x')
        key, pub = _generar_par_pgp()
        autor.perfil.clave_publica_pgp = pub
        autor.perfil.save()

        inspector = User.objects.create_user('insp2', password='x')
        inspector.perfil.rol, _ = Rol.objects.get_or_create(nombre='inspector')
        inspector.perfil.save()

        ubic = Ubicacion.objects.create(nombre='X', region='Metropolitana')
        fuente = Fuente.objects.create(tipo='pozo')
        reporte = Reporte.objects.create(
            usuario=autor, ubicacion=ubic, fuente=fuente, fecha_reporte=timezone.now(),
        )

        c = Client()
        c.force_login(inspector)
        c.post(f'/reporte/{reporte.id}/comentar/', {'contenido': 'Observación privada'})

        com = Comentario.objects.get(reporte=reporte)
        self.assertIn('BEGIN PGP MESSAGE', com.contenido)

        import pgpy
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            texto = key.decrypt(pgpy.PGPMessage.from_blob(com.contenido)).message
        self.assertEqual(texto, 'Observación privada')


class APITest(TestCase):
    def setUp(self):
        ubic = Ubicacion.objects.create(nombre='Y', region='Maule')
        fuente = Fuente.objects.create(tipo='lago')
        Reporte.objects.create(ubicacion=ubic, fuente=fuente, fecha_reporte=timezone.now())

    def test_api_reportes_responde(self):
        r = self.client.get('/api/reportes/')
        self.assertEqual(r.status_code, 200)
        self.assertIn('results', r.json())

    def test_api_es_solo_lectura(self):
        r = self.client.post('/api/reportes/', {})
        self.assertEqual(r.status_code, 405)  # Method Not Allowed
