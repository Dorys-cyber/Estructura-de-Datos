"""
Módulo `main.py`
Punto de entrada principal del proyecto CPE01: Agenda Telefónica POO.

Inicia el servidor web local en http://127.0.0.1:8000/ y abre automáticamente
el navegador predeterminado con la interfaz de 5 pestañas:
1. Registrar, 2. Visualizar, 3. Consultar, 4. Reporte de Resumen y 5. Salir.
"""

from excepciones import ErrorAgenda
from servidor_web_app import HOST, PORT, iniciar_servidor


def main() -> None:
    """Arranca el servidor HTTP local y abre el navegador web automáticamente."""
    try:
        iniciar_servidor(host=HOST, puerto=PORT, abrir_navegador=True)
    except ErrorAgenda as error:
        print(f"[Error de Agenda] {error}")
    except OSError as error:
        print(f"[Error de Red/Puerto] No fue posible abrir el servidor: {error}")


if __name__ == "__main__":
    main()
