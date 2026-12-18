"""
Módulo `contacto.py`
Define la clase `Contacto` y las funciones de validación de sus atributos.

Tipos de datos primitivos empleados y justificados en este módulo:
- str (texto): nombre, teléfono, correo electrónico y categoría.
- int (entero): edad del contacto (validada mediante conversión explícita int()).
- bool (lógico): condición de contacto favorito (True / False).
- str de longitud 1 (carácter): inicial del nombre (ej. 'A') y código de
  categoría ('F', 'T', 'O').
"""

from excepciones import ErrorValidacionContacto

CATEGORIAS_VALIDAS = ("Familia", "Trabajo", "Otro")
CODIGOS_CATEGORIA = ("F", "T", "O")
LONGITUD_MIN_TELEFONO = 7
LONGITUD_MAX_TELEFONO = 15
EDAD_MINIMA = 1
EDAD_MAXIMA = 120


def validar_texto_no_vacio(valor: str, nombre_campo: str) -> str:
    """Valida que un campo de texto no sea vacío ni contenga solo espacios."""
    if not isinstance(valor, str):
        raise ErrorValidacionContacto(
            f"El campo '{nombre_campo}' debe ser una cadena de texto."
        )
    texto_limpio = valor.strip()
    if not texto_limpio:
        raise ErrorValidacionContacto(f"El campo '{nombre_campo}' no puede estar vacío.")
    return texto_limpio


def validar_telefono(telefono: str) -> str:
    """Valida que el teléfono tenga solo dígitos y una longitud válida (7 a 15)."""
    numero_limpio = validar_texto_no_vacio(telefono, "teléfono")
    if not numero_limpio.isdigit():
        raise ErrorValidacionContacto(
            "El teléfono debe contener únicamente dígitos numéricos."
        )
    if not (LONGITUD_MIN_TELEFONO <= len(numero_limpio) <= LONGITUD_MAX_TELEFONO):
        raise ErrorValidacionContacto(
            f"El teléfono debe tener entre {LONGITUD_MIN_TELEFONO} y "
            f"{LONGITUD_MAX_TELEFONO} dígitos."
        )
    return numero_limpio


def validar_correo(correo: str) -> str:
    """Valida que el correo no esté vacío, no tenga espacios y contenga '@' y '.'."""
    correo_limpio = validar_texto_no_vacio(correo, "correo electrónico")
    if " " in correo_limpio:
        raise ErrorValidacionContacto("El correo electrónico no debe contener espacios.")
    if "@" not in correo_limpio or "." not in correo_limpio:
        raise ErrorValidacionContacto("El correo electrónico debe contener '@' y '.'.")

    indice_arroba = correo_limpio.index("@")
    parte_local = correo_limpio[:indice_arroba]
    parte_dominio = correo_limpio[indice_arroba + 1:]

    if not parte_local or "@" in parte_dominio or "." not in parte_dominio:
        raise ErrorValidacionContacto("El formato del correo electrónico no es válido.")
    if parte_dominio.startswith(".") or parte_dominio.endswith("."):
        raise ErrorValidacionContacto("El dominio del correo electrónico no es válido.")
    return correo_limpio


def validar_edad(edad) -> int:
    """
    Convierte explícitamente el valor recibido a entero (int) y valida
    que sea una edad positiva dentro del rango permitido.
    """
    if isinstance(edad, bool):
        raise ErrorValidacionContacto(
            "La edad debe ser un número entero, no un valor lógico."
        )
    try:
        # Conversión explícita de tipos (type casting) a entero (int)
        edad_entera = int(str(edad).strip()) if isinstance(edad, str) else int(edad)
    except (ValueError, TypeError) as exc:
        raise ErrorValidacionContacto("La edad debe ser un número entero válido.") from exc

    if not (EDAD_MINIMA <= edad_entera <= EDAD_MAXIMA):
        raise ErrorValidacionContacto(
            f"La edad debe ser un entero positivo entre {EDAD_MINIMA} y {EDAD_MAXIMA}."
        )
    return edad_entera


def validar_categoria(categoria: str) -> str:
    """Valida que la categoría corresponda a Familia (F), Trabajo (T) u Otro (O)."""
    categoria_limpia = validar_texto_no_vacio(categoria, "categoría")
    for indice, cat_valida in enumerate(CATEGORIAS_VALIDAS):
        codigo = CODIGOS_CATEGORIA[indice]
        if categoria_limpia.lower() in (cat_valida.lower(), codigo.lower()):
            return cat_valida
    raise ErrorValidacionContacto(
        "Categoría inválida. Las opciones permitidas son: F (Familia), T (Trabajo), O (Otro)."
    )


def validar_favorito(favorito) -> bool:
    """Valida y asegura que la condición de favorito sea de tipo lógico (bool)."""
    if isinstance(favorito, bool):
        return favorito
    if isinstance(favorito, str):
        valor = favorito.strip().lower()
        if valor in ("s", "si", "sí", "true", "1"):
            return True
        if valor in ("n", "no", "false", "0"):
            return False
    raise ErrorValidacionContacto("El valor de favorito debe ser lógico (True o False).")


def obtener_indice_categoria(categoria: str) -> int:
    """Retorna el índice de fila (0, 1 o 2) en la matriz 3x2 para una categoría."""
    categoria_normalizada = validar_categoria(categoria)
    return CATEGORIAS_VALIDAS.index(categoria_normalizada)


class Contacto:
    """
    Representa un registro de contacto dentro de la agenda telefónica.
    Todos sus atributos están encapsulados con doble guion bajo (__) y expuestos
    mediante propiedades (@property) con getters y setters validados.
    """

    def __init__(
        self,
        nombre: str,
        telefono: str,
        correo: str,
        categoria: str,
        edad: int,
        favorito: bool,
    ) -> None:
        # Atributos privados encapsulados (__)
        self.__nombre: str = ""
        self.__telefono: str = ""
        self.__correo: str = ""
        self.__categoria: str = ""
        self.__edad: int = 0
        self.__favorito: bool = False
        self.__inicial: str = ""          # Carácter (str de longitud 1)
        self.__codigo_categoria: str = ""  # Carácter (str de longitud 1)

        # Se asignan a través de los setters para garantizar la validación
        self.nombre = nombre
        self.telefono = telefono
        self.correo = correo
        self.categoria = categoria
        self.edad = edad
        self.favorito = favorito

    @property
    def nombre(self) -> str:
        """Tipo str (texto): nombre completo del contacto."""
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        nombre_valido = validar_texto_no_vacio(valor, "nombre")
        self.__nombre = nombre_valido
        # Tipo carácter (str de longitud 1): inicial del nombre en mayúscula
        self.__inicial = str(nombre_valido[0]).upper()

    @property
    def telefono(self) -> str:
        """Tipo str (texto): número telefónico compuesto solo por dígitos."""
        return self.__telefono

    @telefono.setter
    def telefono(self, valor: str) -> None:
        self.__telefono = validar_telefono(valor)

    @property
    def correo(self) -> str:
        """Tipo str (texto): correo electrónico validado."""
        return self.__correo

    @correo.setter
    def correo(self, valor: str) -> None:
        self.__correo = validar_correo(valor)

    @property
    def categoria(self) -> str:
        """Tipo str (texto): Familia, Trabajo u Otro."""
        return self.__categoria

    @categoria.setter
    def categoria(self, valor: str) -> None:
        categoria_valida = validar_categoria(valor)
        self.__categoria = categoria_valida
        # Tipo carácter (str de longitud 1): código 'F', 'T' o 'O'
        indice = CATEGORIAS_VALIDAS.index(categoria_valida)
        self.__codigo_categoria = CODIGOS_CATEGORIA[indice]

    @property
    def edad(self) -> int:
        """Tipo int (entero): edad del contacto."""
        return self.__edad

    @edad.setter
    def edad(self, valor) -> None:
        self.__edad = validar_edad(valor)

    @property
    def favorito(self) -> bool:
        """Tipo bool (lógico): True si es favorito, False en caso contrario."""
        return self.__favorito

    @favorito.setter
    def favorito(self, valor) -> None:
        self.__favorito = validar_favorito(valor)

    @property
    def inicial(self) -> str:
        """Tipo carácter (str de longitud 1): primera letra del nombre."""
        return self.__inicial

    @property
    def codigo_categoria(self) -> str:
        """Tipo carácter (str de longitud 1): 'F' (Familia), 'T' (Trabajo), 'O' (Otro)."""
        return self.__codigo_categoria

    def __str__(self) -> str:
        estado_fav = "Sí" if self.__favorito else "No"
        return (
            f"[{self.__inicial}] {self.__nombre} | Tel: {self.__telefono} | "
            f"Correo: {self.__correo} | Cat: {self.__categoria} ({self.__codigo_categoria}) | "
            f"Edad: {self.__edad} | Favorito: {estado_fav}"
        )
