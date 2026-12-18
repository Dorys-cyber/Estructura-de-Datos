# CPE01 — Agenda Telefónica POO (Python + Interfaz Web)

Aplicación del **Sistema A: Agenda Telefónica** para el Práctico Experimental **CPE01** de **Estructura de Datos**. Implementa Programación Orientada a Objetos (`Contacto` y `AgendaTelefonica` con atributos encapsulados `__`), un **vector** (`list[Contacto]`) para los registros principales, una **matriz 3x2** (`list[list[int]]`) para el reporte de resumen, conversión explícita de tipos (`int`, `float`), validaciones en Python (`try/except`) y **4 contactos de prueba precargados**.

Utiliza únicamente la biblioteca estándar de Python (`http.server` y `webbrowser`), sin dependencias externas.

## Requisitos
- **Python 3.10 o superior** (probado en Python 3.14).
- No requiere instalar paquetes externos ni frameworks pesados.

## Estructura de archivos en `CPE01/`
- `main.py`: Punto de entrada principal; levanta el servidor web en `http://127.0.0.1:8000/` y abre el navegador automáticamente.
- `servidor_web_app.py`: Servidor web ligero con `http.server` y pestañas (`1. Registrar`, `2. Visualizar`, `3. Consultar`, `4. Reporte de Resumen`, `5. Salir`).
- `contacto.py`: Clase `Contacto`, tipos primitivos (`str`, `int`, `bool`, carácter `str` de longitud 1, `float` en cálculos) y validaciones.
- `agenda.py`: Clase `AgendaTelefonica` con el vector de contactos, matriz 3x2, consultas y cálculos estadísticos.
- `test_agenda.py`: Pruebas unitarias y de integración HTTP.
- `README.md`: Documentación de uso.

---

## Paso a paso: Cómo levantar la interfaz web

1. Abre una terminal (PowerShell o CMD) en la raíz `Estructura de Datos` o dentro de `CPE01`.
2. Ejecuta `main.py`:
   - **Desde la raíz `Estructura de Datos`:**
     ```powershell
     python CPE01/main.py
     ```
   - **O desde dentro de `CPE01`:**
     ```powershell
     cd "c:\Users\Turismo\Desktop\Estructura de Datos\CPE01"
     python main.py
     ```
3. El programa iniciará el servidor local y abrirá automáticamente tu navegador en:
   - **http://127.0.0.1:8000/** (si no se abriera solo, copia y pega ese enlace en tu navegador).
4. Navega por las 5 pestañas en la barra superior:
   - **1. Registrar**: Agrega un nuevo contacto al vector con validación en el servidor Python.
   - **2. Visualizar**: Muestra la tabla de todos los contactos registrados.
   - **3. Consultar**: Busca contactos por nombre o por categoría (`F`, `T`, `O`).
   - **4. Reporte de Resumen**: Presenta la matriz 3x2 (categorías × favorito/no favorito), totales, promedio de edad y porcentaje de favoritos.
   - **5. Salir**: Muestra la pantalla de cierre limpio y permite detener el servidor Python de forma segura.

---

## Cómo ejecutar las pruebas automatizadas
Desde la carpeta `CPE01`:
```powershell
python -m unittest test_agenda.py -v
```
