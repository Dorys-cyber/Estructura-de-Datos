"""
Módulo `main.py`
Punto de entrada principal del proyecto CPE01: Agenda Telefónica POO.

Inicia el servidor web local en http://127.0.0.1:8000/ y abre automáticamente
el navegador predeterminado con la interfaz de 5 pestañas:
1. Registrar, 2. Visualizar, 3. Consultar, 4. Reporte de Resumen y 5. Salir.
"""

from web_app import HOST, PORT, iniciar_servidor


def main() -> None:
    """Arranca el servidor HTTP local y abre el navegador web automáticamente."""
    iniciar_servidor(host=HOST, puerto=PORT, abrir_navegador=True)


if __name__ == "__main__":
    main()
