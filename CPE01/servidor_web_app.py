"""
Módulo `servidor_web_app.py`
Servidor web ligero usando únicamente la biblioteca estándar de Python (`http.server`)
para el Sistema A: Agenda Telefónica (CPE01).

Toda la lógica de negocio, encapsulamiento POO (`Contacto` y `AgendaTelefonica`),
vector unidimensional de contactos, matriz 3x2 de resumen, conversiones explícitas
de tipos (`int`, `float`) y validaciones (`try/except`) se ejecutan en Python.
"""

from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
from urllib.parse import parse_qs, urlparse
import webbrowser

from agenda import AgendaTelefonica
from contacto import (
    CATEGORIAS_VALIDAS,
    CODIGOS_CATEGORIA,
    Contacto,
    validar_texto_no_vacio,
)
from excepciones import (
    ContactoDuplicadoError,
    ContactoNoEncontradoError,
    ErrorAgenda,
    ErrorValidacionContacto,
    VectorLlenoError,
)

HOST = "127.0.0.1"
PORT = 8000

# Estado compartido en memoria del servidor protegido por Lock para concurrencia segura.
AGENDA_SERVIDOR = AgendaTelefonica(nombre_agenda="Agenda Telefónica POO", cargar_demo=True)
AGENDA_LOCK = threading.Lock()


class ServidorAgendaHTTP(ThreadingHTTPServer):
    """Servidor HTTP con reutilización de dirección para reinicios rápidos."""

    allow_reuse_address = True


def _valor_campo(datos_form, nombre: str, predeterminado: str = "") -> str:
    """Extrae un campo de texto simple desde los parámetros parseados."""
    valores = datos_form.get(nombre)
    if not valores:
        return predeterminado
    return valores[0]


def _renderizar_tabla_contactos(contactos: list[Contacto], mensaje_vacio: str) -> str:
    """Construye el HTML de la tabla de contactos a partir de un vector list[Contacto]."""
    if not contactos:
        return f'<div class="alerta alerta-info">{escape(mensaje_vacio)}</div>'

    filas_html: list[str] = []
    for indice, c in enumerate(contactos, start=1):
        clase_fav = "badge-fav" if c.favorito else "badge-nofav"
        texto_fav = "Sí" if c.favorito else "No"
        filas_html.append(
            f"""
            <tr>
                <td class="num">{indice}</td>
                <td><span class="avatar-inicial">{escape(c.inicial)}</span></td>
                <td><strong>{escape(c.nombre)}</strong></td>
                <td>{escape(c.telefono)}</td>
                <td>{escape(c.correo)}</td>
                <td><span class="badge-cat">{escape(c.codigo_categoria)} - {escape(c.categoria)}</span></td>
                <td class="num">{c.edad}</td>
                <td><span class="{clase_fav}">{texto_fav}</span></td>
            </tr>
            """
        )

    return f"""
    <div class="tabla-contenedor">
        <table>
            <thead>
                <tr>
                    <th>#</th>
                    <th>Ini.</th>
                    <th>Nombres completos</th>
                    <th>Teléfono</th>
                    <th>Correo electrónico</th>
                    <th>Categoría</th>
                    <th>Edad</th>
                    <th>Favorito</th>
                </tr>
            </thead>
            <tbody>
                {"".join(filas_html)}
            </tbody>
        </table>
    </div>
    <p class="pie-tabla">Registros mostrados desde el vector: <strong>{len(contactos)}</strong></p>
    """


def _renderizar_tab_registrar(
    nombre: str = "",
    telefono: str = "",
    correo: str = "",
    categoria: str = "F",
    edad: str = "",
    favorito: str = "N",
    mensaje_error: str = "",
    mensaje_exito: str = "",
    titulo_error: str = "Error de validación",
) -> str:
    """Renderiza el contenido de la pestaña 1. Registrar."""
    alerta_html = ""
    if mensaje_error:
        alerta_html = (
            f'<div class="alerta alerta-error"><strong>{escape(titulo_error)}:</strong> '
            f'{escape(mensaje_error)}</div>'
        )
    elif mensaje_exito:
        alerta_html = f'<div class="alerta alerta-exito">{escape(mensaje_exito)}</div>'

    opciones_cat: list[str] = []
    for idx, nombre_cat in enumerate(CATEGORIAS_VALIDAS):
        codigo = CODIGOS_CATEGORIA[idx]
        seleccionado = "selected" if categoria.upper() in (codigo, nombre_cat.upper()) else ""
        opciones_cat.append(
            f'<option value="{codigo}" {seleccionado}>{codigo} - {escape(nombre_cat)}</option>'
        )

    fav_si_checked = "checked" if favorito.upper() == "S" else ""
    fav_no_checked = "checked" if favorito.upper() != "S" else ""

    return f"""
    <section class="tarjeta">
        <h2>1. Registrar Contacto</h2>
        <p class="subtitulo">
            Los datos son validados en el servidor Python y almacenados como un objeto
            <code>Contacto</code> dentro del vector unidimensional.
        </p>
        {alerta_html}
        <form method="post" action="/registrar" novalidate class="formulario">
            <div class="rejilla-form">
                <div class="campo campo-completo">
                    <label for="nombre">Nombres completos</label>
                    <input type="text" id="nombre" name="nombre" value="{escape(nombre)}"
                           placeholder="Ej: Ana Mendoza">
                </div>

                <div class="campo">
                    <label for="telefono">Número telefónico (solo dígitos, 7-15)</label>
                    <input type="text" id="telefono" name="telefono" value="{escape(telefono)}"
                           placeholder="Ej: 0991234567">
                </div>

                <div class="campo">
                    <label for="correo">Correo electrónico</label>
                    <input type="text" id="correo" name="correo" value="{escape(correo)}"
                           placeholder="Ej: ana@correo.com">
                </div>

                <div class="campo">
                    <label for="categoria">Categoría (carácter F / T / O)</label>
                    <select id="categoria" name="categoria">
                        {"".join(opciones_cat)}
                    </select>
                </div>

                <div class="campo">
                    <label for="edad">Edad (entero positivo)</label>
                    <input type="text" id="edad" name="edad" value="{escape(edad)}"
                           placeholder="Ej: 28">
                </div>

                <div class="campo campo-completo">
                    <span class="etiqueta-grupo">Contacto favorito (lógico S / N)</span>
                    <div class="grupo-radio">
                        <label class="radio-opcion">
                            <input type="radio" name="favorito" value="S" {fav_si_checked}>
                            <span>S - Sí (Favorito)</span>
                        </label>
                        <label class="radio-opcion">
                            <input type="radio" name="favorito" value="N" {fav_no_checked}>
                            <span>N - No (No favorito)</span>
                        </label>
                    </div>
                </div>
            </div>

            <div class="acciones-form">
                <button type="submit" class="btn btn-primario">Guardar en Vector</button>
                <a href="/?tab=visualizar" class="btn btn-secundario">Ir a Visualizar</a>
            </div>
        </form>
    </section>
    """


def _renderizar_tab_visualizar(agenda: AgendaTelefonica) -> str:
    """Renderiza el contenido de la pestaña 2. Visualizar."""
    contactos = agenda.obtener_todos()
    tabla = _renderizar_tabla_contactos(
        contactos, "No hay contactos registrados todavía en el vector."
    )
    return f"""
    <section class="tarjeta">
        <h2>2. Visualizar Contactos</h2>
        <p class="subtitulo">
            Listado completo recorrido directamente desde el vector de objetos <code>Contacto</code>.
        </p>
        {tabla}
    </section>
    """


def _renderizar_tab_consultar(
    agenda: AgendaTelefonica,
    criterio: str = "nombre",
    texto_nombre: str = "",
    categoria_busq: str = "F",
    ejecutar_busqueda: bool = False,
) -> str:
    """Renderiza el contenido de la pestaña 3. Consultar."""
    resultados_html = ""
    alerta_html = ""

    if ejecutar_busqueda:
        try:
            if criterio == "categoria":
                resultados = agenda.buscar_por_categoria(categoria_busq)
                resultados_html = _renderizar_tabla_contactos(
                    resultados,
                    f"No se encontraron contactos en la categoría '{categoria_busq}'.",
                )
            else:
                texto_valido = validar_texto_no_vacio(texto_nombre, "nombre a buscar")
                resultados = agenda.buscar_por_nombre(texto_valido)
                resultados_html = _renderizar_tabla_contactos(
                    resultados,
                    f"No se encontraron coincidencias para '{texto_valido}'.",
                )
        except ErrorValidacionContacto as error:
            alerta_html = f'<div class="alerta alerta-error"><strong>Error en consulta:</strong> {escape(str(error))}</div>'
        except ContactoNoEncontradoError as error:
            alerta_html = f'<div class="alerta alerta-info">{escape(str(error))}</div>'
        except ErrorAgenda as error:
            alerta_html = f'<div class="alerta alerta-error"><strong>Error en agenda:</strong> {escape(str(error))}</div>'

    nombre_checked = "checked" if criterio != "categoria" else ""
    cat_checked = "checked" if criterio == "categoria" else ""

    opciones_cat: list[str] = []
    for idx, nombre_cat in enumerate(CATEGORIAS_VALIDAS):
        codigo = CODIGOS_CATEGORIA[idx]
        seleccionado = "selected" if categoria_busq.upper() in (codigo, nombre_cat.upper()) else ""
        opciones_cat.append(
            f'<option value="{codigo}" {seleccionado}>{codigo} - {escape(nombre_cat)}</option>'
        )

    return f"""
    <section class="tarjeta">
        <h2>3. Consultar Contacto por Criterio</h2>
        <p class="subtitulo">
            Busca contactos dentro del vector filtrando por nombre o por categoría.
        </p>
        {alerta_html}
        <form method="get" action="/" novalidate class="formulario">
            <input type="hidden" name="tab" value="consultar">
            <input type="hidden" name="buscar" value="1">

            <div class="campo">
                <span class="etiqueta-grupo">Criterio de búsqueda</span>
                <div class="grupo-radio">
                    <label class="radio-opcion">
                        <input type="radio" name="criterio" value="nombre" {nombre_checked}>
                        <span>Buscar por nombre</span>
                    </label>
                    <label class="radio-opcion">
                        <input type="radio" name="criterio" value="categoria" {cat_checked}>
                        <span>Buscar por categoría</span>
                    </label>
                </div>
            </div>

            <div class="rejilla-form">
                <div class="campo">
                    <label for="valor_nombre">Nombre o parte del nombre</label>
                    <input type="text" id="valor_nombre" name="valor" value="{escape(texto_nombre)}"
                           placeholder="Ej: Ana">
                </div>

                <div class="campo">
                    <label for="cat_consulta">Categoría (si buscas por categoría)</label>
                    <select id="cat_consulta" name="categoria">
                        {"".join(opciones_cat)}
                    </select>
                </div>
            </div>

            <div class="acciones-form">
                <button type="submit" class="btn btn-primario">Consultar</button>
            </div>
        </form>
        {resultados_html}
    </section>
    """


def _renderizar_tab_reporte(agenda: AgendaTelefonica) -> str:
    """Renderiza el contenido de la pestaña 4. Reporte de Resumen (matriz 3x2)."""
    matriz = agenda.matriz_resumen
    totales_fila, totales_columna, total_general = agenda.obtener_totales_matriz()
    promedio_edad = agenda.calcular_promedio_edad()
    porcentaje_favoritos = agenda.calcular_porcentaje_favoritos()

    filas_matriz: list[str] = []
    for i, nombre_cat in enumerate(CATEGORIAS_VALIDAS):
        codigo = CODIGOS_CATEGORIA[i]
        filas_matriz.append(
            f"""
            <tr>
                <td><strong>{escape(codigo)} - {escape(nombre_cat)}</strong></td>
                <td class="num">{matriz[i][0]}</td>
                <td class="num">{matriz[i][1]}</td>
                <td class="num"><strong>{totales_fila[i]}</strong></td>
            </tr>
            """
        )

    return f"""
    <section class="tarjeta">
        <h2>4. Reporte de Resumen (Matriz 3x2)</h2>
        <p class="subtitulo">
            Conteo generado desde la matriz bidimensional <code>3x2</code> (3 categorías × 2 estados de favorito)
            y estadísticas calculadas con conversión explícita a <code>float</code>.
        </p>

        <div class="tabla-contenedor">
            <table>
                <thead>
                    <tr>
                        <th>Categoría (Fila)</th>
                        <th class="num">Favorito (Col. 0)</th>
                        <th class="num">No favorito (Col. 1)</th>
                        <th class="num">Total por categoría</th>
                    </tr>
                </thead>
                <tbody>
                    {"".join(filas_matriz)}
                </tbody>
                <tfoot>
                    <tr>
                        <th>TOTAL GENERAL</th>
                        <th class="num">{totales_columna[0]}</th>
                        <th class="num">{totales_columna[1]}</th>
                        <th class="num">{total_general}</th>
                    </tr>
                </tfoot>
            </table>
        </div>

        <div class="tarjetas-metricas">
            <div class="metrica">
                <span class="metrica-etiqueta">Total de contactos (int)</span>
                <strong class="metrica-valor">{total_general}</strong>
            </div>
            <div class="metrica">
                <span class="metrica-etiqueta">Promedio de edad (float)</span>
                <strong class="metrica-valor">{promedio_edad:.2f} años</strong>
            </div>
            <div class="metrica">
                <span class="metrica-etiqueta">Porcentaje de favoritos (float)</span>
                <strong class="metrica-valor">{porcentaje_favoritos:.2f}%</strong>
            </div>
        </div>
    </section>
    """


def _renderizar_tab_salir(agenda: AgendaTelefonica) -> str:
    """Renderiza el contenido de la pestaña 5. Salir."""
    return f"""
    <section class="tarjeta tarjeta-centro">
        <h2>5. Salir del Sistema</h2>
        <p class="subtitulo">
            Has finalizado tu consulta en la <strong>Agenda Telefónica POO</strong>.
            Actualmente hay <strong>{agenda.total_contactos}</strong> contacto(s) almacenado(s) en el vector.
        </p>
        <div class="acciones-salir">
            <a href="/?tab=registrar" class="btn btn-secundario">Volver a la Agenda</a>
            <form method="post" action="/salir">
                <button type="submit" class="btn btn-peligro">Cerrar sesión y detener servidor</button>
            </form>
        </div>
    </section>
    """


def construir_pagina_html(tab_activa: str, contenido_principal: str, total_vector: int) -> str:
    """Ensambla el documento HTML completo con encabezado, barra de navegación y estilos."""
    tabs_definidas = (
        ("registrar", "1. Registrar"),
        ("visualizar", "2. Visualizar"),
        ("consultar", "3. Consultar"),
        ("reporte", "4. Reporte de Resumen"),
        ("salir", "5. Salir"),
    )

    enlaces_nav: list[str] = []
    for clave, etiqueta in tabs_definidas:
        clase_activa = "activo" if tab_activa == clave else ""
        enlaces_nav.append(
            f'<a href="/?tab={clave}" class="nav-tab {clase_activa}">{escape(etiqueta)}</a>'
        )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Agenda Telefónica POO - CPE01</title>
    <style>
        :root {{
            --fondo: #f1f5f9;
            --superficie: #ffffff;
            --primario: #1d4ed8;
            --primario-oscuro: #1e40af;
            --texto: #0f172a;
            --texto-suave: #475569;
            --borde: #cbd5e1;
            --exito-bg: #dcfce7;
            --exito-txt: #166534;
            --error-bg: #fee2e2;
            --error-txt: #991b1b;
            --info-bg: #e0f2fe;
            --info-txt: #075985;
            --peligro: #dc2626;
        }}
        * {{ box-sizing: border-box; }}
        body {{
            margin: 0;
            font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
            background: var(--fondo);
            color: var(--texto);
            line-height: 1.5;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }}
        .contenedor {{
            max-width: 1020px;
            width: 100%;
            margin: 0 auto;
            padding: 1.5rem 1rem 2rem;
            flex: 1;
        }}
        .encabezado {{
            background: linear-gradient(135deg, #0f172a, #1e3a8a);
            color: #ffffff;
            padding: 1.5rem;
            border-radius: 12px;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.15);
        }}
        .encabezado h1 {{
            margin: 0;
            font-size: 1.65rem;
        }}
        .encabezado p {{
            margin: 0.2rem 0 0;
            color: #cbd5e1;
            font-size: 0.92rem;
        }}
        .indicador-vector {{
            background: rgba(255, 255, 255, 0.14);
            border: 1px solid rgba(255, 255, 255, 0.25);
            padding: 0.55rem 0.95rem;
            border-radius: 999px;
            font-size: 0.9rem;
            font-weight: 600;
        }}
        .nav-barra {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin: 1.25rem 0;
            background: var(--superficie);
            padding: 0.5rem;
            border-radius: 10px;
            border: 1px solid var(--borde);
        }}
        .nav-tab {{
            text-decoration: none;
            color: var(--texto-suave);
            padding: 0.6rem 1rem;
            border-radius: 8px;
            font-weight: 600;
            font-size: 0.95rem;
            transition: background 0.15s, color 0.15s;
        }}
        .nav-tab:hover {{
            background: #e2e8f0;
            color: var(--texto);
        }}
        .nav-tab.activo {{
            background: var(--primario);
            color: #ffffff;
        }}
        .tarjeta {{
            background: var(--superficie);
            border: 1px solid var(--borde);
            border-radius: 12px;
            padding: 1.5rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
        }}
        .tarjeta h2 {{
            margin-top: 0;
            margin-bottom: 0.35rem;
            font-size: 1.3rem;
        }}
        .subtitulo {{
            color: var(--texto-suave);
            margin-top: 0;
            margin-bottom: 1.25rem;
            font-size: 0.95rem;
        }}
        .rejilla-form {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 1rem;
        }}
        .campo {{
            display: flex;
            flex-direction: column;
            gap: 0.35rem;
            margin-bottom: 0.75rem;
        }}
        .campo-completo {{
            grid-column: 1 / -1;
        }}
        label, .etiqueta-grupo {{
            font-weight: 600;
            font-size: 0.9rem;
        }}
        input[type="text"], select {{
            padding: 0.6rem 0.75rem;
            border: 1px solid var(--borde);
            border-radius: 8px;
            font-size: 0.95rem;
            width: 100%;
        }}
        input[type="text"]:focus, select:focus {{
            outline: 2px solid #93c5fd;
            border-color: var(--primario);
        }}
        .grupo-radio {{
            display: flex;
            flex-wrap: wrap;
            gap: 1rem;
            padding: 0.35rem 0;
        }}
        .radio-opcion {{
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            font-weight: 500;
            cursor: pointer;
        }}
        .acciones-form {{
            margin-top: 1rem;
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.75rem;
        }}
        .btn {{
            display: inline-block;
            border: none;
            border-radius: 8px;
            padding: 0.68rem 1.2rem;
            font-size: 0.95rem;
            font-weight: 600;
            cursor: pointer;
            text-decoration: none;
        }}
        .btn-primario {{
            background: var(--primario);
            color: #ffffff;
        }}
        .btn-primario:hover {{
            background: var(--primario-oscuro);
        }}
        .btn-secundario {{
            background: #e2e8f0;
            color: var(--texto);
        }}
        .btn-peligro {{
            background: var(--peligro);
            color: #ffffff;
        }}
        .alerta {{
            padding: 0.85rem 1rem;
            border-radius: 8px;
            margin-bottom: 1rem;
            font-size: 0.95rem;
        }}
        .alerta-exito {{ background: var(--exito-bg); color: var(--exito-txt); }}
        .alerta-error {{ background: var(--error-bg); color: var(--error-txt); }}
        .alerta-info {{ background: var(--info-bg); color: var(--info-txt); }}
        .tabla-contenedor {{
            overflow-x: auto;
            margin-top: 1rem;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.92rem;
        }}
        th, td {{
            padding: 0.68rem 0.75rem;
            border-bottom: 1px solid #e2e8f0;
            text-align: left;
        }}
        thead th {{
            background: #f8fafc;
            font-weight: 700;
            border-bottom: 2px solid var(--borde);
        }}
        tfoot th {{
            background: #f1f5f9;
            border-top: 2px solid var(--borde);
        }}
        .num {{ text-align: right; }}
        .avatar-inicial {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 28px;
            height: 28px;
            border-radius: 50%;
            background: #dbeafe;
            color: #1e40af;
            font-weight: 700;
        }}
        .badge-cat {{
            background: #f1f5f9;
            border: 1px solid #cbd5e1;
            padding: 0.2rem 0.55rem;
            border-radius: 6px;
            font-size: 0.84rem;
            white-space: nowrap;
        }}
        .badge-fav {{
            background: #fef3c7;
            color: #92400e;
            padding: 0.2rem 0.55rem;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.82rem;
        }}
        .badge-nofav {{
            background: #e2e8f0;
            color: #475569;
            padding: 0.2rem 0.55rem;
            border-radius: 999px;
            font-size: 0.82rem;
        }}
        .pie-tabla {{
            margin-top: 0.75rem;
            color: var(--texto-suave);
            font-size: 0.9rem;
        }}
        .tarjetas-metricas {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin-top: 1.5rem;
        }}
        .metrica {{
            background: #f8fafc;
            border: 1px solid var(--borde);
            border-radius: 10px;
            padding: 1rem;
            display: flex;
            flex-direction: column;
            gap: 0.25rem;
        }}
        .metrica-etiqueta {{
            font-size: 0.86rem;
            color: var(--texto-suave);
        }}
        .metrica-valor {{
            font-size: 1.4rem;
            color: var(--primario-oscuro);
        }}
        .tarjeta-centro {{ text-align: center; }}
        .acciones-salir {{
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 0.85rem;
            margin-top: 1rem;
        }}
        .pie-pagina {{
            background: var(--superficie);
            border-top: 1px solid var(--borde);
            color: var(--texto-suave);
            font-size: 0.85rem;
            padding: 0.85rem 1rem;
            margin-top: auto;
        }}
        .pie-pagina-contenido {{
            max-width: 1020px;
            margin: 0 auto;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 0.5rem 1rem;
        }}
    </style>
</head>
<body>
    <div class="contenedor">
        <header class="encabezado">
            <div>
                <h1>Agenda Telefónica POO</h1>
                <p>Práctico Experimental CPE01 · Estructura de Datos (Vector + Matriz 3x2)</p>
            </div>
            <div class="indicador-vector">
                Vector de contactos: {total_vector} registrado(s)
            </div>
        </header>

        <nav class="nav-barra" aria-label="Menú principal">
            {"".join(enlaces_nav)}
        </nav>

        <main>
            {contenido_principal}
        </main>
    </div>

    <footer class="pie-pagina">
        <div class="pie-pagina-contenido">
            <span>CPE01 · Programación Orientada a Objetos en Python</span>
            <span>Tipos activos: entero (int), real (float), carácter (char), texto (str), lógico (bool)</span>
        </div>
    </footer>
</body>
</html>
"""


def _pagina_despedida_html(total_vector: int) -> str:
    """Construye la página final cuando el servidor se detiene limpiamente."""
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Sesión cerrada - Agenda Telefónica POO</title>
    <style>
        body {{
            font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
            background: #f1f5f9;
            color: #0f172a;
            display: grid;
            place-items: center;
            min-height: 100vh;
            margin: 0;
        }}
        .caja {{
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 12px;
            padding: 2rem;
            max-width: 480px;
            text-align: center;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08);
        }}
    </style>
</head>
<body>
    <div class="caja">
        <h1>Sesión finalizada</h1>
        <p>El servidor Python de <strong>Agenda Telefónica POO</strong> se ha detenido correctamente.</p>
        <p>Contactos gestionados en el vector durante la sesión: <strong>{total_vector}</strong>.</p>
        <p>Ya puedes cerrar esta pestaña del navegador.</p>
    </div>
</body>
</html>
"""


class ManejadorAgenda(BaseHTTPRequestHandler):
    """Controlador HTTP que delega toda la lógica a `AgendaTelefonica`."""

    def log_message(self, format: str, *args) -> None:
        """Registra peticiones HTTP en consola de forma limpia."""
        print(f"[HTTP] {self.address_string()} - {format % args}")

    def _enviar_html(self, contenido_html: str, codigo: int = 200) -> None:
        datos = contenido_html.encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self) -> None:
        ruta_parseada = urlparse(self.path)
        if ruta_parseada.path != "/":
            self._enviar_html(
                construir_pagina_html(
                    "registrar",
                    '<div class="alerta alerta-error">Ruta no encontrada.</div>',
                    AGENDA_SERVIDOR.total_contactos,
                ),
                codigo=404,
            )
            return

        parametros = parse_qs(ruta_parseada.query, keep_blank_values=True)
        tab = _valor_campo(parametros, "tab", "registrar").lower()

        with AGENDA_LOCK:
            total = AGENDA_SERVIDOR.total_contactos
            if tab == "visualizar":
                contenido = _renderizar_tab_visualizar(AGENDA_SERVIDOR)
            elif tab == "consultar":
                criterio = _valor_campo(parametros, "criterio", "nombre")
                valor = _valor_campo(parametros, "valor", "")
                categoria = _valor_campo(parametros, "categoria", "F")
                ejecutar = _valor_campo(parametros, "buscar", "0") == "1"
                contenido = _renderizar_tab_consultar(
                    AGENDA_SERVIDOR,
                    criterio=criterio,
                    texto_nombre=valor,
                    categoria_busq=categoria,
                    ejecutar_busqueda=ejecutar,
                )
            elif tab == "reporte":
                contenido = _renderizar_tab_reporte(AGENDA_SERVIDOR)
            elif tab == "salir":
                contenido = _renderizar_tab_salir(AGENDA_SERVIDOR)
            else:
                tab = "registrar"
                contenido = _renderizar_tab_registrar()

        self._enviar_html(construir_pagina_html(tab, contenido, total))

    def do_POST(self) -> None:
        ruta = urlparse(self.path).path
        try:
            longitud = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            longitud = 0
        cuerpo = self.rfile.read(longitud).decode("utf-8", errors="replace")
        datos_form = parse_qs(cuerpo, keep_blank_values=True)

        if ruta == "/registrar":
            nombre = _valor_campo(datos_form, "nombre")
            telefono = _valor_campo(datos_form, "telefono")
            correo = _valor_campo(datos_form, "correo")
            categoria = _valor_campo(datos_form, "categoria", "F")
            edad = _valor_campo(datos_form, "edad")
            favorito = _valor_campo(datos_form, "favorito", "N")

            with AGENDA_LOCK:
                try:
                    contacto_nuevo = AGENDA_SERVIDOR.registrar_contacto(
                        nombre=nombre,
                        telefono=telefono,
                        correo=correo,
                        categoria=categoria,
                        edad=edad,
                        favorito=favorito,
                    )
                    contenido = _renderizar_tab_registrar(
                        mensaje_exito=(
                            f"Contacto '{contacto_nuevo.nombre}' ({contacto_nuevo.codigo_categoria}) "
                            "registrado correctamente en el vector."
                        )
                    )
                except ErrorValidacionContacto as error:
                    contenido = _renderizar_tab_registrar(
                        nombre=nombre,
                        telefono=telefono,
                        correo=correo,
                        categoria=categoria,
                        edad=edad,
                        favorito=favorito,
                        mensaje_error=str(error),
                        titulo_error="Error de validación",
                    )
                except ContactoDuplicadoError as error:
                    contenido = _renderizar_tab_registrar(
                        nombre=nombre,
                        telefono=telefono,
                        correo=correo,
                        categoria=categoria,
                        edad=edad,
                        favorito=favorito,
                        mensaje_error=str(error),
                        titulo_error="Contacto duplicado",
                    )
                except VectorLlenoError as error:
                    contenido = _renderizar_tab_registrar(
                        nombre=nombre,
                        telefono=telefono,
                        correo=correo,
                        categoria=categoria,
                        edad=edad,
                        favorito=favorito,
                        mensaje_error=str(error),
                        titulo_error="Capacidad llena",
                    )
                except ErrorAgenda as error:
                    contenido = _renderizar_tab_registrar(
                        nombre=nombre,
                        telefono=telefono,
                        correo=correo,
                        categoria=categoria,
                        edad=edad,
                        favorito=favorito,
                        mensaje_error=str(error),
                        titulo_error="Error en agenda",
                    )
                total = AGENDA_SERVIDOR.total_contactos

            self._enviar_html(construir_pagina_html("registrar", contenido, total))
            return

        if ruta == "/salir":
            with AGENDA_LOCK:
                total = AGENDA_SERVIDOR.total_contactos
            self._enviar_html(_pagina_despedida_html(total))
            # Apaga el servidor en un hilo aparte para completar el envío de la respuesta HTTP.
            threading.Thread(target=self.server.shutdown, daemon=True).start()
            return

        self._enviar_html(
            construir_pagina_html(
                "registrar",
                '<div class="alerta alerta-error">Acción no soportada.</div>',
                AGENDA_SERVIDOR.total_contactos,
            ),
            codigo=404,
        )


def _abrir_navegador_seguro(url: str) -> None:
    """Intenta abrir la URL en el navegador predeterminado sin interrumpir el servidor."""
    try:
        webbrowser.open(url)
    except Exception as error:
        print(f"[Aviso] No se pudo abrir el navegador automáticamente: {error}")


def iniciar_servidor(
    host: str = HOST,
    puerto: int = PORT,
    abrir_navegador: bool = True,
) -> None:
    """Inicia el servidor HTTP ligero y abre el navegador automáticamente."""
    try:
        servidor = ServidorAgendaHTTP((host, puerto), ManejadorAgenda)
    except OSError as error:
        print(f"[Error] No se pudo iniciar el servidor web en {host}:{puerto} ({error}).")
        return

    url = f"http://{host}:{puerto}/"
    print("====================================================")
    print("   Agenda Telefónica POO - Interfaz Web (Python)    ")
    print("====================================================")
    print(f"Servidor activo en: {url}")
    print("Presione Ctrl+C en la consola o use '5. Salir' en la web para cerrar.")

    if abrir_navegador:
        temporizador = threading.Timer(0.4, _abrir_navegador_seguro, args=(url,))
        temporizador.daemon = True
        temporizador.start()

    try:
        servidor.serve_forever()
    except ErrorAgenda as error:
        print(f"[Error] Se produjo un error en la agenda: {error}")
    except KeyboardInterrupt:
        print("\n[Info] Cierre solicitado desde consola. Deteniendo servidor...")
    finally:
        servidor.server_close()
        print("[Info] Servidor HTTP detenido limpiamente.")


if __name__ == "__main__":
    iniciar_servidor(abrir_navegador=True)
