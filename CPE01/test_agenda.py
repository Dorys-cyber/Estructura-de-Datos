"""Pruebas unitarias y de integración web para el Sistema A: Agenda Telefónica."""

import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

from agenda import AgendaTelefonica
from contacto import Contacto
from excepciones import (
    ContactoDuplicadoError,
    ContactoNoEncontradoError,
    ErrorAgenda,
    ErrorValidacionContacto,
    VectorLlenoError,
)
import servidor_web_app


class TestContactoYAgenda(unittest.TestCase):
    """Verifica POO, estructuras obligatorias, tipos primitivos y validaciones."""

    def test_tipos_primitivos_y_encapsulamiento(self) -> None:
        contacto = Contacto(
            nombre="Elena Rivas",
            telefono="0991112233",
            correo="elena.rivas@correo.com",
            categoria="F",  # Código carácter F -> Familia
            edad="27",  # type: ignore[arg-type] # Prueba casting explícito int(edad_str)
            favorito=True,
        )
        self.assertIsInstance(contacto.nombre, str)
        self.assertIsInstance(contacto.telefono, str)
        self.assertIsInstance(contacto.correo, str)
        self.assertEqual(contacto.categoria, "Familia")
        self.assertIsInstance(contacto.edad, int)
        self.assertEqual(contacto.edad, 27)
        self.assertIsInstance(contacto.favorito, bool)
        self.assertTrue(contacto.favorito)
        self.assertEqual(len(contacto.inicial), 1)
        self.assertEqual(contacto.inicial, "E")
        self.assertEqual(len(contacto.codigo_categoria), 1)
        self.assertEqual(contacto.codigo_categoria, "F")

        # Verifica encapsulamiento privado con __
        with self.assertRaises(AttributeError):
            _ = contacto.__nombre  # type: ignore[attr-defined]

    def test_validaciones_contacto(self) -> None:
        self.assertTrue(issubclass(ErrorAgenda, Exception))
        self.assertTrue(issubclass(ErrorValidacionContacto, ErrorAgenda))
        self.assertTrue(issubclass(VectorLlenoError, ErrorAgenda))
        self.assertTrue(issubclass(ContactoDuplicadoError, ErrorAgenda))
        self.assertTrue(issubclass(ContactoNoEncontradoError, ErrorAgenda))

        with self.assertRaises(ErrorValidacionContacto):
            Contacto("", "0991112233", "a@b.com", "Familia", 20, False)
        with self.assertRaises(ErrorValidacionContacto):
            Contacto("Ana", "099abc", "a@b.com", "Familia", 20, False)
        with self.assertRaises(ErrorValidacionContacto):
            Contacto("Ana", "12345", "a@b.com", "Familia", 20, False)
        with self.assertRaises(ErrorValidacionContacto):
            Contacto("Ana", "0991112233", "correo_invalido", "Familia", 20, False)
        with self.assertRaises(ErrorValidacionContacto):
            Contacto("Ana", "0991112233", "a@b.com", "Amigos", 20, False)
        with self.assertRaises(ErrorValidacionContacto):
            Contacto("Ana", "0991112233", "a@b.com", "Familia", -5, False)
        with self.assertRaises(ErrorValidacionContacto):
            Contacto("Ana", "0991112233", "a@b.com", "Familia", "abc", False)  # type: ignore[arg-type]
        with self.assertRaises(ErrorValidacionContacto):
            Contacto("Ana", "0991112233", "a@b.com", "Familia", True, False)  # type: ignore[arg-type]

    def test_vector_matriz_y_reporte_demo(self) -> None:
        agenda = AgendaTelefonica(cargar_demo=True)
        self.assertIsInstance(agenda.contactos, list)
        self.assertEqual(agenda.total_contactos, 4)

        # Matriz 3x2 esperada para los 4 contactos precargados:
        # Familia: [1 fav, 0 no fav]
        # Trabajo: [1 fav, 1 no fav]
        # Otro:    [0 fav, 1 no fav]
        self.assertEqual(agenda.matriz_resumen, [[1, 0], [1, 1], [0, 1]])

        filas, columnas, total = agenda.obtener_totales_matriz()
        self.assertEqual(filas, [1, 2, 1])
        self.assertEqual(columnas, [2, 2])
        self.assertEqual(total, 4)

        promedio = agenda.calcular_promedio_edad()
        porcentaje = agenda.calcular_porcentaje_favoritos()
        self.assertIsInstance(promedio, float)
        self.assertIsInstance(porcentaje, float)
        self.assertAlmostEqual(promedio, (28 + 35 + 31 + 22) / 4.0)
        self.assertAlmostEqual(porcentaje, 50.0)

    def test_consultas_por_criterio(self) -> None:
        agenda = AgendaTelefonica(cargar_demo=True)
        por_nombre = agenda.buscar_por_nombre("ana")
        self.assertEqual(len(por_nombre), 1)
        self.assertEqual(por_nombre[0].nombre, "Ana Mendoza")

        por_categoria = agenda.buscar_por_categoria("T")
        self.assertEqual(len(por_categoria), 2)

        with self.assertRaises(ErrorValidacionContacto):
            agenda.buscar_por_nombre("   ")
        with self.assertRaises(ErrorValidacionContacto):
            agenda.buscar_por_categoria("Inexistente")
        with self.assertRaises(ContactoNoEncontradoError):
            agenda.buscar_por_nombre("ZzzNoExiste")

        agenda_vacia = AgendaTelefonica(cargar_demo=False)
        with self.assertRaises(ContactoNoEncontradoError):
            agenda_vacia.buscar_por_categoria("Familia")

    def test_duplicados_y_vector_lleno(self) -> None:
        agenda = AgendaTelefonica(cargar_demo=True, capacidad_maxima=4)
        with self.assertRaises(VectorLlenoError):
            agenda.registrar_contacto("Otro", "0990001111", "otro@mail.com", "Otro", 25, False)

        agenda_con_espacio = AgendaTelefonica(cargar_demo=True, capacidad_maxima=10)
        with self.assertRaises(ContactoDuplicadoError):
            agenda_con_espacio.registrar_contacto(
                "Duplicado Tel", "0991234567", "nuevo@correo.com", "Familia", 30, False
            )
        with self.assertRaises(ContactoDuplicadoError):
            agenda_con_espacio.registrar_contacto(
                "Duplicado Correo", "0990009999", "ANA.MENDOZA@CORREO.COM", "Familia", 30, False
            )


class TestInterfazWeb(unittest.TestCase):
    """Prueba las rutas GET y POST del servidor HTTP de `servidor_web_app.py`."""

    def setUp(self) -> None:
        servidor_web_app.AGENDA_SERVIDOR = AgendaTelefonica(
            nombre_agenda="Agenda Telefónica POO", cargar_demo=True
        )
        self.servidor = servidor_web_app.ServidorAgendaHTTP(
            ("127.0.0.1", 0), servidor_web_app.ManejadorAgenda
        )
        self.puerto = self.servidor.server_address[1]
        self.hilo = threading.Thread(target=self.servidor.serve_forever, daemon=True)
        self.hilo.start()

    def tearDown(self) -> None:
        self.servidor.shutdown()
        self.servidor.server_close()
        self.hilo.join(timeout=2)

    def _leer_url(self, ruta: str, datos_post: dict | None = None) -> tuple[int, str]:
        url = f"http://127.0.0.1:{self.puerto}{ruta}"
        data = urlencode(datos_post).encode("utf-8") if datos_post is not None else None
        try:
            with urlopen(url, data=data, timeout=3) as resp:
                return resp.status, resp.read().decode("utf-8")
        except HTTPError as err:
            return err.code, err.read().decode("utf-8")

    def test_navegacion_y_registro_web(self) -> None:
        estado, html_inicio = self._leer_url("/")
        self.assertEqual(estado, 200)
        self.assertIn("Agenda Telefónica POO", html_inicio)
        self.assertIn("Vector de contactos: 4 registrado(s)", html_inicio)
        self.assertIn("1. Registrar", html_inicio)
        self.assertIn("2. Visualizar", html_inicio)
        self.assertIn("3. Consultar", html_inicio)
        self.assertIn("4. Reporte de Resumen", html_inicio)
        self.assertIn("5. Salir", html_inicio)
        self.assertIn("Guardar en Vector", html_inicio)
        self.assertIn('href="/?tab=visualizar" class="btn btn-secundario">Ir a Visualizar</a>', html_inicio)
        self.assertIn("CPE01 · Programación Orientada a Objetos en Python", html_inicio)
        self.assertIn("Tipos activos: entero (int), real (float), carácter (char), texto (str), lógico (bool)", html_inicio)

        # Registro inválido (edad no numérica) debe mostrar error y mantener 4 contactos
        estado, html_err = self._leer_url(
            "/registrar",
            {
                "nombre": "Luis Vega",
                "telefono": "0998887766",
                "correo": "luis@correo.com",
                "categoria": "O",
                "edad": "abc",
                "favorito": "S",
            },
        )
        self.assertEqual(estado, 200)
        self.assertIn("Error de validación:", html_err)
        self.assertIn("Vector de contactos: 4 registrado(s)", html_err)

        # Registro válido debe incrementar el vector a 5
        estado, html_ok = self._leer_url(
            "/registrar",
            {
                "nombre": "Luis Vega",
                "telefono": "0998887766",
                "correo": "luis@correo.com",
                "categoria": "O",
                "edad": "34",
                "favorito": "S",
            },
        )
        self.assertEqual(estado, 200)
        self.assertIn("registrado correctamente en el vector", html_ok)
        self.assertIn("Vector de contactos: 5 registrado(s)", html_ok)

        # Visualizar, Consultar, Reporte y Salir
        _, html_vis = self._leer_url("/?tab=visualizar")
        self.assertIn("Luis Vega", html_vis)

        _, html_cons = self._leer_url("/?tab=consultar&buscar=1&criterio=nombre&valor=Luis")
        self.assertIn("Luis Vega", html_cons)

        # Consulta sin resultados debe manejar ContactoNoEncontradoError limpiamente
        _, html_no_enc = self._leer_url("/?tab=consultar&buscar=1&criterio=nombre&valor=NoExisteXYZ")
        self.assertIn("No se encontraron contactos", html_no_enc)

        # Registro duplicado por HTTP debe mostrar Contacto duplicado
        _, html_dup = self._leer_url(
            "/registrar",
            {
                "nombre": "Luis Clon",
                "telefono": "0998887766",
                "correo": "clon@correo.com",
                "categoria": "O",
                "edad": "34",
                "favorito": "N",
            },
        )
        self.assertIn("Contacto duplicado:", html_dup)
        self.assertIn("Vector de contactos: 5 registrado(s)", html_dup)

        _, html_rep = self._leer_url("/?tab=reporte")
        self.assertIn("Reporte de Resumen (Matriz 3x2)", html_rep)
        self.assertIn("60.00%", html_rep)  # 3 favoritos de 5 = 60.00%
        self.assertIn("30.00 años", html_rep)  # (28+35+31+22+34)/5 = 30.00

        _, html_salir = self._leer_url("/?tab=salir")
        self.assertIn("5. Salir del Sistema", html_salir)

    def test_vector_lleno_web(self) -> None:
        servidor_web_app.AGENDA_SERVIDOR = AgendaTelefonica(
            nombre_agenda="Agenda Telefónica POO", cargar_demo=True, capacidad_maxima=4
        )
        estado, html_lleno = self._leer_url(
            "/registrar",
            {
                "nombre": "Nuevo Sin Cupo",
                "telefono": "0997776655",
                "correo": "sincupo@correo.com",
                "categoria": "F",
                "edad": "29",
                "favorito": "N",
            },
        )
        self.assertEqual(estado, 200)
        self.assertIn("Capacidad llena:", html_lleno)
        self.assertIn("Vector de contactos: 4 registrado(s)", html_lleno)

    def test_apertura_automatica_navegador(self) -> None:
        with patch("servidor_web_app.webbrowser.open") as mock_open:
            servidor_web_app._abrir_navegador_seguro("http://127.0.0.1:8000/")
            mock_open.assert_called_once_with("http://127.0.0.1:8000/")


if __name__ == "__main__":
    unittest.main()
