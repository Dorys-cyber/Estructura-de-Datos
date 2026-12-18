"""
Módulo `excepciones.py`
Define la jerarquía de excepciones personalizadas para el Sistema A:
Agenda Telefónica (CPE01), todas heredando de `Exception`.
"""


class ErrorAgenda(Exception):
    """Excepción base para cualquier error de dominio en la agenda telefónica."""


class ErrorValidacionContacto(ErrorAgenda):
    """Se lanza cuando algún dato de entrada o atributo del contacto es inválido."""


class VectorLlenoError(ErrorAgenda):
    """Se lanza cuando el vector de contactos alcanza su capacidad máxima."""


class ContactoDuplicadoError(ErrorAgenda):
    """Se lanza al intentar registrar un contacto con teléfono o correo duplicado."""


class ContactoNoEncontradoError(ErrorAgenda):
    """Se lanza cuando una búsqueda no arroja coincidencias en el vector."""
