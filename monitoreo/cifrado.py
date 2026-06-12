"""Cifrado OpenPGP de mensajes con PGPy.

El usuario genera su par de claves en Kleopatra, exporta la clave PÚBLICA y la
sube a la app. La app cifra los comentarios con esa clave pública; solo el dueño
de la clave privada puede descifrarlos (en Kleopatra).
"""
import warnings

import pgpy


class ErrorCifrado(Exception):
    """El texto no se pudo cifrar (clave inválida o sin capacidad de cifrado)."""


def cifrar_para(clave_publica_armored, texto):
    """Cifra `texto` con la clave pública PGP (formato ASCII armor) dada.

    Devuelve el mensaje cifrado en ASCII armor (-----BEGIN PGP MESSAGE-----).
    """
    if not (clave_publica_armored or '').strip():
        raise ErrorCifrado("El destinatario no tiene una clave pública PGP cargada.")

    try:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            clave, _ = pgpy.PGPKey.from_blob(clave_publica_armored)
            mensaje = pgpy.PGPMessage.new(texto)
            try:
                return str(clave.encrypt(mensaje))
            except Exception:
                # Las claves de Kleopatra usan una subclave de cifrado aparte
                for sub in clave.subkeys.values():
                    try:
                        return str(sub.encrypt(mensaje))
                    except Exception:
                        continue
                raise ErrorCifrado("La clave pública no tiene una subclave de cifrado válida.")
    except ErrorCifrado:
        raise
    except Exception as exc:
        raise ErrorCifrado("La clave pública PGP no es válida.") from exc


def es_clave_valida(clave_publica_armored):
    """True si el texto parece una clave pública PGP que puede cifrar."""
    try:
        cifrar_para(clave_publica_armored, "test")
        return True
    except ErrorCifrado:
        return False
