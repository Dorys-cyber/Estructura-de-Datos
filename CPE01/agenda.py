"""
Módulo `agenda.py`
Define la clase `AgendaTelefonica`, encargada de gestionar:
1. Un VECTOR (lista unidimensional de Python) con los objetos `Contacto`.
2. Una MATRIZ 3x2 (lista bidimensional de Python) para el reporte de resumen:
   - Filas (3): 0 -> Familia, 1 -> Trabajo, 2 -> Otro.
   - Columnas (2): 0 -> Favorito (True), 1 -> No favorito (False).
3. Operaciones de registro, listado, consulta por criterio y cálculos estadísticos
   con conversión explícita a tipo real (`float`).

Nota de cumplimiento estricto: No se utilizan diccionarios (`dict`) ni conjuntos (`set`)
para almacenar los contactos ni la matriz de resumen.
"""

from contacto import (
    CATEGORIAS_VALIDAS,
    Contacto,
    obtener_indice_categoria,
    validar_categoria,
    validar_texto_no_vacio,
)
from excepciones import (
    ContactoDuplicadoError,
    ContactoNoEncontradoError,
    ErrorValidacionContacto,
    VectorLlenoError,
)

CAPACIDAD_MAXIMA_DEFECTO = 50


class AgendaTelefonica:
    """
    Gestiona el vector de contactos, la matriz de resumen 3x2,
    las validaciones de negocio y los reportes estadísticos.
    """

    def __init__(
        self,
        nombre_agenda: str = "Sistema A: Agenda Telefónica",
        cargar_demo: bool = True,
        capacidad_maxima: int = CAPACIDAD_MAXIMA_DEFECTO,
    ) -> None:
        # Atributos privados encapsulados (__)
        self.__nombre_agenda: str = ""
        self.__capacidad_maxima: int = CAPACIDAD_MAXIMA_DEFECTO
        # Estructura obligatoria 1: VECTOR (lista unidimensional) de objetos Contacto
        self.__contactos: list[Contacto] = []
        # Estructura obligatoria 2: MATRIZ 3x2 (lista bidimensional)
        # Filas: Familia (0), Trabajo (1), Otro (2)
        # Columnas: Favorito (0), No favorito (1)
        self.__matriz_resumen: list[list[int]] = [
            [0, 0],
            [0, 0],
            [0, 0],
        ]

        if isinstance(capacidad_maxima, bool) or not isinstance(capacidad_maxima, int) or capacidad_maxima < 1:
            raise ErrorValidacionContacto(
                "La capacidad máxima del vector debe ser un entero positivo."
            )
        self.__capacidad_maxima = capacidad_maxima
        self.nombre_agenda = nombre_agenda
        if cargar_demo:
            self.cargar_datos_prueba()

    @property
    def nombre_agenda(self) -> str:
        """Tipo str (texto): título identificador de la agenda."""
        return self.__nombre_agenda

    @nombre_agenda.setter
    def nombre_agenda(self, valor: str) -> None:
        self.__nombre_agenda = validar_texto_no_vacio(valor, "nombre de la agenda")

    @property
    def contactos(self) -> list[Contacto]:
        """Retorna una copia del vector unidimensional de contactos."""
        return list(self.__contactos)

    @property
    def matriz_resumen(self) -> list[list[int]]:
        """Retorna una copia de la matriz bidimensional 3x2 de resumen."""
        return [fila[:] for fila in self.__matriz_resumen]

    @property
    def total_contactos(self) -> int:
        """Tipo int (entero): cantidad total de contactos almacenados en el vector."""
        return len(self.__contactos)

    @property
    def capacidad_maxima(self) -> int:
        """Tipo int (entero): límite máximo de contactos permitidos en el vector."""
        return self.__capacidad_maxima

    def cargar_datos_prueba(self) -> None:
        """
        Precarga 4 contactos de prueba que cubren las 3 categorías
        (Familia, Trabajo, Otro) y ambas condiciones de favorito (True/False)
        para facilitar la demostración inmediata del sistema.
        """
        datos_demo = (
            ("Ana Mendoza", "0991234567", "ana.mendoza@correo.com", "Familia", 28, True),
            ("Carlos Paredes", "0987654321", "cparedes@empresa.ec", "Trabajo", 35, True),
            ("Lucía Torres", "0971122334", "lucia.torres@mail.com", "Trabajo", 31, False),
            ("Mateo Salazar", "0969988776", "mateo.s@ejemplo.org", "Otro", 22, False),
        )
        for nombre, telefono, correo, categoria, edad, favorito in datos_demo:
            self.registrar_contacto(nombre, telefono, correo, categoria, edad, favorito)

    def registrar_contacto(
        self,
        nombre: str,
        telefono: str,
        correo: str,
        categoria: str,
        edad,
        favorito,
    ) -> Contacto:
        """
        Crea un objeto `Contacto` validado, verifica capacidad del vector y duplicados,
        lo agrega al vector `__contactos` y actualiza la matriz 3x2 `__matriz_resumen`.
        """
        if len(self.__contactos) >= self.__capacidad_maxima:
            raise VectorLlenoError(
                f"El vector alcanzó su capacidad máxima ({self.__capacidad_maxima} contactos)."
            )

        nuevo_contacto = Contacto(
            nombre=nombre,
            telefono=telefono,
            correo=correo,
            categoria=categoria,
            edad=edad,
            favorito=favorito,
        )

        for existente in self.__contactos:
            if existente.telefono == nuevo_contacto.telefono:
                raise ContactoDuplicadoError(
                    f"Ya existe un contacto registrado con el teléfono '{nuevo_contacto.telefono}'."
                )
            if existente.correo.lower() == nuevo_contacto.correo.lower():
                raise ContactoDuplicadoError(
                    f"Ya existe un contacto registrado con el correo '{nuevo_contacto.correo}'."
                )

        self.__contactos.append(nuevo_contacto)
        self.actualizar_matriz_resumen()
        return nuevo_contacto

    def actualizar_matriz_resumen(self) -> None:
        """
        Recalcula la matriz bidimensional 3x2 recorriendo el vector de contactos.
        - Fila: índice según categoría (0=Familia, 1=Trabajo, 2=Otro).
        - Columna: 0 si es favorito (True), 1 si no es favorito (False).
        """
        self.__matriz_resumen = [
            [0, 0],
            [0, 0],
            [0, 0],
        ]
        for contacto in self.__contactos:
            fila = obtener_indice_categoria(contacto.categoria)
            columna = 0 if contacto.favorito else 1
            self.__matriz_resumen[fila][columna] += 1

    def obtener_todos(self) -> list[Contacto]:
        """Devuelve el vector completo de contactos registrados."""
        return self.contactos

    def buscar_por_nombre(self, criterio_nombre: str) -> list[Contacto]:
        """
        Busca contactos cuyo nombre contenga el texto indicado (sin distinguir mayúsculas).
        Retorna un vector (lista unidimensional) con las coincidencias o lanza
        `ContactoNoEncontradoError` si no hay resultados.
        """
        texto_busqueda = validar_texto_no_vacio(criterio_nombre, "nombre a buscar").lower()
        resultados: list[Contacto] = []
        for contacto in self.__contactos:
            if texto_busqueda in contacto.nombre.lower():
                resultados.append(contacto)
        if not resultados:
            raise ContactoNoEncontradoError(
                f"No se encontraron contactos cuyo nombre contenga '{criterio_nombre.strip()}'."
            )
        return resultados

    def buscar_por_categoria(self, criterio_categoria: str) -> list[Contacto]:
        """
        Busca contactos pertenecientes a una categoría válida (Familia, Trabajo, Otro).
        Retorna un vector (lista unidimensional) con las coincidencias o lanza
        `ContactoNoEncontradoError` si no hay resultados.
        """
        categoria_valida = validar_categoria(criterio_categoria)
        resultados: list[Contacto] = []
        for contacto in self.__contactos:
            if contacto.categoria == categoria_valida:
                resultados.append(contacto)
        if not resultados:
            raise ContactoNoEncontradoError(
                f"No se encontraron contactos registrados en la categoría '{categoria_valida}'."
            )
        return resultados

    def calcular_promedio_edad(self) -> float:
        """
        Calcula el promedio de edad de los contactos como número real (float).
        Emplea conversión explícita float() sobre la suma y el total.
        """
        cantidad = len(self.__contactos)
        if cantidad == 0:
            return 0.0
        suma_edades = 0
        for contacto in self.__contactos:
            suma_edades += contacto.edad
        # Conversión explícita de tipos (type casting) a real (float)
        return float(suma_edades) / float(cantidad)

    def calcular_porcentaje_favoritos(self) -> float:
        """
        Calcula el porcentaje de contactos favoritos respecto al total (float).
        Lee el conteo directamente de la columna 0 de la matriz 3x2 y usa float().
        """
        cantidad = len(self.__contactos)
        if cantidad == 0:
            return 0.0
        total_favoritos = 0
        for fila in range(len(CATEGORIAS_VALIDAS)):
            total_favoritos += self.__matriz_resumen[fila][0]
        # Conversión explícita de tipos (type casting) a real (float)
        return (float(total_favoritos) / float(cantidad)) * 100.0

    def obtener_totales_matriz(self) -> tuple[list[int], list[int], int]:
        """
        Calcula los totales de la matriz 3x2 usando vectores de enteros:
        - totales_por_fila: vector de 3 elementos [Familia, Trabajo, Otro]
        - totales_por_columna: vector de 2 elementos [Favoritos, No favoritos]
        - total_general: entero (int)
        """
        self.actualizar_matriz_resumen()
        totales_por_fila: list[int] = [0, 0, 0]
        totales_por_columna: list[int] = [0, 0]
        total_general: int = 0

        for i in range(3):
            for j in range(2):
                valor = self.__matriz_resumen[i][j]
                totales_por_fila[i] += valor
                totales_por_columna[j] += valor
                total_general += valor

        return totales_por_fila, totales_por_columna, total_general
