# importa herramientas que permiten crear clases abstractas y metodos que se van a implementar en las clases hijas
from abc import ABC, abstractmethod
from datetime import date, timedelta
from typing import Protocol, runtime_checkable


# Excepción base de la biblioteca
class BibliotecaError(Exception):
    """Excepción general del sistema de biblioteca."""
    pass


# Excepciones para los flujos alternos
class MaterialNoEncontradoError(BibliotecaError):
    pass



class SinEjemplaresError(BibliotecaError):
    pass


class LimitePrestamosError(BibliotecaError):
    pass


class UsuarioNoValidoError(BibliotecaError):
    pass


class ErrorNotificacion(BibliotecaError):
    pass


class PrestamoYaDevueltoError(BibliotecaError):
    pass

#Representa la informacion comun de cualquier material.
class Material(ABC):

    def __init__(self, titulo, autor, genero, anio_publicacion, isbn):
        self.__titulo = titulo
        self.__autor = autor
        self.__genero = genero
        self.__anio_publicacion = anio_publicacion
        self.__isbn = isbn

    @property
    def titulo(self):
        return self.__titulo

    @property
    def autor(self):
        return self.__autor

    @property
    def genero(self):
        return self.__genero

    @property
    def anio_publicacion(self):
        return self.__anio_publicacion

    @property
    def isbn(self):
        return self.__isbn

    #Devuelve el plazo de prestamo permitido
    @abstractmethod
    def dias_prestamo(self, formato=None):

    #Registra la salida de un ejemplar o licencia
     @abstractmethod
     def prestar(self, formato=None):

    #Registra la devolucion de un ejemplar o licencia
      @abstractmethod
      def devolver(self, formato=None):


       def __str__(self):
        return f"{self.__titulo} - {self.__autor} (ISBN: {self.__isbn})"



class LibroFisico(Material):


    def __init__(
        self, titulo, autor, genero, anio_publicacion, isbn,
        ejemplares_totales=1, **datos_adicionales
    ):
        super().__init__(
            titulo, autor, genero, anio_publicacion, isbn,
            **datos_adicionales
        )

        if ejemplares_totales < 0:
            raise ValueError("Los ejemplares totales no pueden ser negativos.")

        self.__ejemplares_totales = ejemplares_totales
        self.__ejemplares_disponibles = ejemplares_totales

    @property
    def ejemplares_totales(self):
        return self.__ejemplares_totales

    @property
    def ejemplares_disponibles(self):
        return self.__ejemplares_disponibles

    def dias_prestamo(self, formato=None):
        return 14

    def prestar(self, formato=None):
     if self.__ejemplares_disponibles <= 0:
        raise SinEjemplaresError(
            f"No hay ejemplares disponibles de '{self.titulo}'."
        )

     self.__ejemplares_disponibles -= 1

    def devolver(self, formato=None):
        if self.__ejemplares_disponibles >= self.__ejemplares_totales:
            raise ValueError("No hay prestamos fisicos pendientes para devolver.")
        self.__ejemplares_disponibles += 1

# Material digital que controla licencias disponibles
class LibroDigital(Material):


    def __init__(
        self, titulo, autor, genero, anio_publicacion, isbn,
        licencias_totales=1, **datos_adicionales
    ):
        super().__init__(
            titulo, autor, genero, anio_publicacion, isbn,
            **datos_adicionales
        )

        if licencias_totales < 0:
            raise ValueError("Las licencias totales no pueden ser negativas.")

        self.__licencias_totales = licencias_totales
        self.__licencias_disponibles = licencias_totales

    @property
    def licencias_totales(self):
        return self.__licencias_totales

    @property
    def licencias_disponibles(self):
        return self.__licencias_disponibles

    def dias_prestamo(self, formato=None):
        return 7

    def prestar(self, formato=None):
      if self.__licencias_disponibles <= 0:
        raise SinEjemplaresError(
            f"No hay licencias disponibles de '{self.titulo}'."
        )

      self.__licencias_disponibles -= 1

    def devolver(self, formato=None):
        if self.__licencias_disponibles >= self.__licencias_totales:
            raise ValueError("No hay prestamos digitales pendientes para devolver.")
        self.__licencias_disponibles += 1

class LibroHibrido(LibroFisico, LibroDigital):

    def __init__(
        self, titulo, autor, genero, anio_publicacion, isbn,
        ejemplares_totales=1, licencias_totales=1
    ):
        # La cadena MRO pasa por LibroFisico -> LibroDigital -> Material.
        super().__init__(
            titulo=titulo,
            autor=autor,
            genero=genero,
            anio_publicacion=anio_publicacion,
            isbn=isbn,
            ejemplares_totales=ejemplares_totales,
            licencias_totales=licencias_totales
        )

    def _validar_formato(self, formato):
        formato = "fisico" if formato is None else formato.lower()
        if formato not in ("fisico", "digital"):
            raise ValueError("El formato debe ser 'fisico' o 'digital'.")
        return formato

    def dias_prestamo(self, formato=None):
        formato = self._validar_formato(formato)
        if formato == "fisico":
            return LibroFisico.dias_prestamo(self)
        return LibroDigital.dias_prestamo(self)

    def prestar(self, formato=None):
        formato = self._validar_formato(formato)
        if formato == "fisico":
            LibroFisico.prestar(self)
        else:
            LibroDigital.prestar(self)

    def devolver(self, formato=None):
        formato = self._validar_formato(formato)
        if formato == "fisico":
            LibroFisico.devolver(self)
        else:
            LibroDigital.devolver(self)



class Catalogo:

    def __init__(self):
        self._materiales = {}  # ISBN -> Material

    def agregar_material(self, material):
        if not isinstance(material, Material):
            raise TypeError("Solo se pueden agregar objetos de tipo Material.")

        if material.isbn in self._materiales:
            raise ValueError("Ya existe un material con ese ISBN.")

        self._materiales[material.isbn] = material

    def buscar_material(self, isbn):
     try:
        return self._materiales[isbn]

     except KeyError as error:
        raise MaterialNoEncontradoError(
            f"ISBN {isbn} no esta en el catalogo."
        ) from error

    @property
    def materiales(self):
        return tuple(self._materiales.values())



class Usuario(ABC):

    def __init__(self, nombre, numero_documento, correo):
        self.__nombre = nombre
        self.__numero_documento = numero_documento
        self.__correo = correo

    @property
    def nombre(self):
        return self.__nombre

    @property
    def numero_documento(self):
        return self.__numero_documento

    @property
    def correo(self):
        return self.__correo

    @property
    def tipo(self):
        return type(self).__name__.lower()

    @abstractmethod
    def limite_prestamos(self):
        """Cantidad maxima de prestamos activos al mismo tiempo."""

    def __str__(self):
        return f"{self.nombre} ({self.tipo})"



class PoliticaMulta(ABC):

    @abstractmethod
    def calcular_multa(self, dias_retraso):
        """Calcula la multa según la política correspondiente."""
        pass

class MultaEstudiante(PoliticaMulta):

    def calcular_multa(self, dias_retraso):
        return max(0, dias_retraso) * 500


class MultaDocente(PoliticaMulta):

    def calcular_multa(self, dias_retraso):
        return max(0, dias_retraso) * 300


class MultaExterno(PoliticaMulta):

    def calcular_multa(self, dias_retraso):
        return max(0, dias_retraso) * 1000


class MultaInvestigador(PoliticaMulta):

    def calcular_multa(self, dias_retraso):
        return 0



class Estudiante(Usuario):
    """Usuario estudiante: maximo 3 prestamos y $500 por dia de retraso."""

    def __init__(self, nombre, numero_documento, correo, codigo_estudiantil):
        super().__init__(nombre, numero_documento, correo)
        self.__codigo_estudiantil = codigo_estudiantil

    @property
    def codigo_estudiantil(self):
        return self.__codigo_estudiantil

    def limite_prestamos(self):
        return 3


class Docente(Usuario):
    """Usuario docente: maximo 5 prestamos y $300 por dia de retraso."""

    def __init__(self, nombre, numero_documento, correo, codigo_empleado):
        super().__init__(nombre, numero_documento, correo)
        self.__codigo_empleado = codigo_empleado

    @property
    def codigo_empleado(self):
        return self.__codigo_empleado

    def limite_prestamos(self):
        return 5


class Externo(Usuario):
    """Usuario externo: maximo 1 prestamo y $1000 por dia de retraso."""

    def __init__(self, nombre, numero_documento, correo, entidad_procedencia=None):
        super().__init__(nombre, numero_documento, correo)
        self.__entidad_procedencia = entidad_procedencia

    @property
    def entidad_procedencia(self):
        return self.__entidad_procedencia

    def limite_prestamos(self):
        return 1


class Investigador(Usuario):
    """Tipo adicional propuesto en la guia: 10 prestamos y sin multa."""

    def limite_prestamos(self):
        return 10



class Trabajador:

    def __init__(self, nombre, usuario, contrasena):
        self.__nombre = nombre
        self.__usuario = usuario
        self.__contrasena = contrasena

    @property
    def nombre(self):
        return self.__nombre

    @property
    def usuario(self):
        return self.__usuario

    def verificar_contrasena(self, contrasena):
        return self.__contrasena == contrasena



class Prestamo:

    def __init__(
        self, material, usuario, fecha_prestamo,
        fecha_devolucion_esperada, formato=None
    ):
        if not isinstance(material, Material):
            raise TypeError("El material debe ser una instancia de Material.")
        if not isinstance(usuario, Usuario):
            raise TypeError("El usuario debe ser una instancia de Usuario.")
        if fecha_devolucion_esperada < fecha_prestamo:
            raise ValueError("La fecha esperada no puede ser anterior al prestamo.")

        self.__material = material
        self.__usuario = usuario
        self.__fecha_prestamo = fecha_prestamo
        self.__fecha_devolucion_esperada = fecha_devolucion_esperada
        self.__fecha_devolucion_real = None
        self.__formato = formato

    @classmethod
    def registrar_hoy(cls, material, usuario, formato=None):
        hoy = date.today()
        plazo = material.dias_prestamo(formato)
        return cls(
            material,
            usuario,
            hoy,
            hoy + timedelta(days=plazo),
            formato
        )

    @property
    def material(self):
        return self.__material

    # Alias para mantener compatibilidad con codigo que use prestamo.libro.
    @property
    def libro(self):
        return self.__material

    @property
    def usuario(self):
        return self.__usuario

    @property
    def fecha_prestamo(self):
        return self.__fecha_prestamo

    @property
    def fecha_devolucion_esperada(self):
        return self.__fecha_devolucion_esperada

    @property
    def fecha_devolucion_real(self):
        return self.__fecha_devolucion_real

    @property
    def formato(self):
        return self.__formato

    @property
    def activo(self):
        return self.__fecha_devolucion_real is None

    def dias_retraso(self, fecha_real):
        return max(0, (fecha_real - self.__fecha_devolucion_esperada).days)

    def registrar_devolucion(self, fecha_real):
        if not self.activo:
            raise ValueError("Este prestamo ya fue devuelto.")
        if fecha_real < self.__fecha_prestamo:
            raise ValueError("La devolucion no puede ser anterior al prestamo.")
        self.__fecha_devolucion_real = fecha_real

    def __str__(self):
        estado = "Activo" if self.activo else "Devuelto"
        return (
            f"Prestamo: {self.material.titulo} | Usuario: {self.usuario.nombre} "
            f"| Devolver antes de: {self.fecha_devolucion_esperada} | {estado}"
        )



class ComprobantePrestamo:

    __slots__ = (
        "__titulo", "__nombre_usuario", "__fecha_prestamo",
        "__fecha_devolucion_esperada"
    )

    def __init__(self, prestamo):
        self.__titulo = prestamo.material.titulo
        self.__nombre_usuario = prestamo.usuario.nombre
        self.__fecha_prestamo = prestamo.fecha_prestamo
        self.__fecha_devolucion_esperada = prestamo.fecha_devolucion_esperada

    @property
    def titulo(self):
        return self.__titulo

    @property
    def nombre_usuario(self):
        return self.__nombre_usuario

    @property
    def fecha_prestamo(self):
        return self.__fecha_prestamo

    @property
    def fecha_devolucion_esperada(self):
        return self.__fecha_devolucion_esperada

    def __str__(self):
        return (
            f"COMPROBANTE\nMaterial: {self.titulo}\n"
            f"Usuario: {self.nombre_usuario}\n"
            f"Fecha de prestamo: {self.fecha_prestamo}\n"
            f"Fecha limite: {self.fecha_devolucion_esperada}"
        )



class Notificador(ABC):

    @abstractmethod
    def enviar(self, destinatario, mensaje):
        """Envia un mensaje a un destinatario."""


class NotificadorConsola(Notificador):
    """Implementacion que muestra el mensaje en la consola."""

    def enviar(self, destinatario, mensaje):
        print(f"[Consola] Para {destinatario}: {mensaje}")


class NotificadorCorreo(Notificador):
    """Simula el envio de correos almacenando los mensajes."""

    def __init__(self):
        self.bandeja_salida = []

    def enviar(self, destinatario, mensaje):
        self.bandeja_salida.append((destinatario, mensaje))



class Biblioteca:

    def __init__(self, nombre, catalogo, politicas, canal):
     self.nombre = nombre
     self._catalogo = catalogo
     self._politicas = politicas
     self._prestamos = []
     self._canal = canal

    def agregar_material(self, material):
     self._catalogo.agregar_material(material)

    def buscar_material(self, isbn):
     return self._catalogo.buscar_material(isbn)


    def prestamos_activos_de(self, usuario):
        return [
            prestamo for prestamo in self._prestamos
            if prestamo.usuario is usuario and prestamo.activo
        ]


    def prestar(self, isbn, usuario, formato=None):
        if not isinstance(usuario, Usuario):
         raise UsuarioNoValidoError(
        "El solicitante debe ser un Usuario válido."
    )

        material = self.buscar_material(isbn)

        if len(self.prestamos_activos_de(usuario)) >= usuario.limite_prestamos():
          raise LimitePrestamosError(f"{usuario.nombre} alcanzó su limite de prestamos."
    )

        # Primero se calcula y valida el plazo; luego se modifica el inventario.
        plazo = material.dias_prestamo(formato)
        fecha_prestamo = date.today()
        fecha_limite = fecha_prestamo + timedelta(days=plazo)

        material.prestar(formato)

        prestamo = Prestamo(
            material, usuario, fecha_prestamo, fecha_limite, formato
        )
        self._prestamos.append(prestamo)

        self._canal.enviar(
            usuario.correo,
            f"Prestamo de {material.titulo}: devolver antes del {fecha_limite}."
        )
        return prestamo

    def devolver(self, prestamo, fecha_real=None):

         if prestamo not in self._prestamos:
            raise ValueError("El prestamo no pertenece a esta biblioteca.")

         if not prestamo.activo:
           raise PrestamoYaDevueltoError("Este prestamo ya fue devuelto."
    )

         fecha_real = date.today() if fecha_real is None else fecha_real

         dias_tarde = prestamo.dias_retraso(fecha_real)

        # Obtener la politica correspondiente al usuario
         politica = self._politicas[prestamo.usuario.tipo]

        # Calcular la multa
         multa = politica.calcular_multa(dias_tarde)

        # Liberar el material y registrar la devolucion
         prestamo.material.devolver(prestamo.formato)
         prestamo.registrar_devolucion(fecha_real)

         if multa > 0:
            self._canal.enviar(
                prestamo.usuario.correo,
                f"Devolucion con {dias_tarde} dias de retraso. Multa: ${multa}."
            )

         return multa


    @property
    def catalogo(self):
     return self._catalogo.materiales

    @property
    def prestamos(self):
     return tuple(self._prestamos)


class ServicioSMS:

    def __init__(self):
        self.enviados = []

    def enviar(self, destinatario, mensaje):
        self.enviados.append((destinatario, mensaje[:160]))


@runtime_checkable
class CanalNotificacion(Protocol):
    """Describe la forma que debe tener un canal de notificacion."""

    def enviar(self, destinatario, mensaje):
        ...



def crear_biblioteca():
    catalogo = Catalogo()

    # Crear el canal de notificación
    canal = NotificadorConsola()

    # Crear las políticas de multas
    politicas = {
        "estudiante": MultaEstudiante(),
        "docente": MultaDocente(),
        "externo": MultaExterno(),
        "investigador": MultaInvestigador()
    }

    # Crear la biblioteca
    biblioteca = Biblioteca(
        "Biblioteca Universitaria",
        catalogo,
        politicas,
        canal
    )

    return biblioteca



def procesar_solicitudes(biblioteca, solicitudes):

    for solicitud in solicitudes:

        try:
            # Intentar realizar el préstamo
            prestamo = biblioteca.prestar(
                solicitud["isbn"],
                solicitud["usuario"]
            )

        except BibliotecaError as error:
            # Se ejecuta cuando ocurre un error propio de la biblioteca
            print(f"Solicitud rechazada: {error}")

        else:
            # Se ejecuta si el préstamo fue exitoso
            print(f"Solicitud aprobada: {prestamo}")

        finally:
            # Se ejecuta siempre, haya ocurrido un error o no
            print("Procesamiento de solicitud finalizado.\n")



    # Crear un entorno independiente para las pruebas
if __name__ == "__main__":
    catalogo_pruebas = Catalogo()
    canal_pruebas = NotificadorConsola()

    politicas_prueba = {
        "estudiante": MultaEstudiante(),
        "docente": MultaDocente(),
        "externo": MultaExterno(),
        "investigador": MultaInvestigador()
    }

    biblioteca_pruebas = Biblioteca(
        "Biblioteca de Pruebas",
        catalogo_pruebas,
        politicas_prueba,
        canal_pruebas
    )



    politicas_prueba = [
        MultaEstudiante(),
        MultaDocente(),
        MultaExterno(),
        MultaInvestigador()
    ]

    for politica in politicas_prueba:
        print(
            f"{type(politica).__name__}: "
            f"${politica.calcular_multa(5)}"
        )



    # Crear libros físicos
    libro1 = LibroFisico(
        "Cien años de soledad",
        "Gabriel García Márquez",
        "Novela",
        1967,
        "ISBN-PRUEBA-001",
        ejemplares_totales=5
    )

    libro2 = LibroFisico(
        "Introducción a Python",
        "Autor de prueba",
        "Programación",
        2024,
        "ISBN-PRUEBA-002",
        ejemplares_totales=3
    )

    # Agregar materiales a la biblioteca
    biblioteca_pruebas.agregar_material(libro1)
    biblioteca_pruebas.agregar_material(libro2)

    # Consultar materiales registrados
    for material in biblioteca_pruebas.catalogo:
        print(material.titulo, "-", material.isbn)



    # Buscar un material existente
    material_encontrado = catalogo_pruebas.buscar_material(
        "ISBN-PRUEBA-001"
    )

    print("Material encontrado:", material_encontrado.titulo)

    # Buscar un ISBN inexistente
    try:
        catalogo_pruebas.buscar_material("ISBN-NO-EXISTE")

    except MaterialNoEncontradoError as error:
        print("Excepción capturada:", error)
        print("Causa original:", type(error.__cause__).__name__)


    # Crear usuarios de prueba
    estudiante_prueba = Estudiante(
        "Camila Ruiz",
        "1093812345",
        "camila@universidad.edu",
        "EST-001"
    )

    docente_prueba = Docente(
        "Carlos Pérez",
        "1093812346",
        "carlos@universidad.edu",
        "DOC-001"
    )

    externo_prueba = Externo(
        "Laura Gómez",
        "1093812347",
        "laura@gmail.com",
        "Empresa externa"
    )

    investigador_prueba = Investigador(
        "Andrés López",
        "1093812348",
        "andres@universidad.edu"
    )

    usuarios_prueba = [
        estudiante_prueba,
        docente_prueba,
        externo_prueba,
        investigador_prueba
    ]

    for usuario in usuarios_prueba:
        print(
            f"{usuario.nombre} | "
            f"Tipo: {usuario.tipo} | "
            f"Límite: {usuario.limite_prestamos()}"
        )



    # Realizar un préstamo
    prestamo_prueba = biblioteca_pruebas.prestar(
        "ISBN-PRUEBA-001",
        estudiante_prueba
    )

    # Consultar los resultados
    print("\nInformación del préstamo:")
    print(prestamo_prueba)

    print("Préstamo activo:", prestamo_prueba.activo)
    print("Ejemplares disponibles:", libro1.ejemplares_disponibles)

    """**Prueba de devolución de materiales y cálculo de multas**

    Se simula la devolución de un material después de cinco días de retraso respecto a la fecha esperada. El objetivo es comprobar que la biblioteca calcule los días de retraso, consulte la política correspondiente al usuario y determine el valor de la multa.

    También se verifica que el préstamo cambie a estado devuelto y que el ejemplar vuelva a estar disponible en el catálogo.
    """

    # Simular una devolución con 5 días de retraso
    fecha_tardia = (
        prestamo_prueba.fecha_devolucion_esperada
        + timedelta(days=5)
    )

    # Registrar la devolución
    multa_prueba = biblioteca_pruebas.devolver(
        prestamo_prueba,
        fecha_tardia
    )

    print("\nResultados de la devolución:")
    print("Multa calculada:", multa_prueba)
    print("Préstamo activo:", prestamo_prueba.activo)
    print("Ejemplares disponibles:", libro1.ejemplares_disponibles)



    # Crear un libro sin ejemplares disponibles
    libro_agotado = LibroFisico(
        "Libro sin disponibilidad",
        "Autor de prueba",
        "Consulta",
        2020,
        "ISBN-PRUEBA-AGOTADO",
        ejemplares_totales=0
    )

    biblioteca_pruebas.agregar_material(libro_agotado)

    # Intentar realizar el préstamo
    try:
        biblioteca_pruebas.prestar(
            "ISBN-PRUEBA-AGOTADO",
            estudiante_prueba
        )

    except SinEjemplaresError as error:
        print("Excepción capturada:", error)



    # Crear cuatro libros para la prueba
    for numero in range(1, 5):
        libro = LibroFisico(
            f"Libro límite {numero}",
            "Autor de prueba",
            "Prueba",
            2025,
            f"ISBN-LIMITE-{numero}",
            ejemplares_totales=2
        )

        biblioteca_pruebas.agregar_material(libro)

    # Crear un estudiante nuevo
    estudiante_limite = Estudiante(
        "Juan Torres",
        "1093812350",
        "juan@universidad.edu",
        "EST-002"
    )

    # Realizar los tres préstamos permitidos
    for numero in range(1, 4):
        biblioteca_pruebas.prestar(
            f"ISBN-LIMITE-{numero}",
            estudiante_limite
        )

    print(
        "Préstamos activos:",
        len(biblioteca_pruebas.prestamos_activos_de(estudiante_limite))
    )

    # Intentar realizar un cuarto préstamo
    try:
        biblioteca_pruebas.prestar(
            "ISBN-LIMITE-4",
            estudiante_limite
        )

    except LimitePrestamosError as error:
        print("Excepción capturada:", error)



    try:
        biblioteca_pruebas.devolver(prestamo_prueba)

    except PrestamoYaDevueltoError as error:
        print("Excepción capturada:", error)



    # Crear un libro para la solicitud válida
    libro_solicitud = LibroFisico(
        "Aprendiendo Python",
        "Autor de prueba",
        "Programación",
        2025,
        "ISBN-SOLICITUD-001",
        ejemplares_totales=2
    )

    biblioteca_pruebas.agregar_material(libro_solicitud)

    # Crear un material agotado
    libro_solicitud_agotado = LibroFisico(
        "Libro agotado para solicitudes",
        "Autor de prueba",
        "Consulta",
        2025,
        "ISBN-SOLICITUD-002",
        ejemplares_totales=0
    )

    biblioteca_pruebas.agregar_material(libro_solicitud_agotado)

    # Crear un usuario nuevo
    docente_solicitudes = Docente(
        "Pedro Ramírez",
        "1093812351",
        "pedro@universidad.edu",
        "DOC-002"
    )

    # Crear las solicitudes
    solicitudes_prueba = [
        {
            "isbn": "ISBN-SOLICITUD-001",
            "usuario": docente_solicitudes
        },
        {
            "isbn": "ISBN-NO-EXISTE",
            "usuario": docente_solicitudes
        },
        {
            "isbn": "ISBN-SOLICITUD-002",
            "usuario": docente_solicitudes
        }
    ]

    # Procesar las solicitudes
    procesar_solicitudes(
        biblioteca_pruebas,
        solicitudes_prueba
    )


    # Crear un nuevo préstamo para generar el comprobante
    prestamo_comprobante = biblioteca_pruebas.prestar(
        "ISBN-SOLICITUD-001",
        docente_solicitudes
    )

    # Crear el comprobante
    comprobante = ComprobantePrestamo(prestamo_comprobante)

    # Mostrar el comprobante
    print(comprobante)