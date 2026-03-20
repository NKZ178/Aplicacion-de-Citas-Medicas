from logica.sistema_citas import SistemaCitas


class Actor:
    """
    Actor base.
    Relacion: _sistema -> SistemaCitas (proxy OO roles).
    """
    ROL     = "base"
    NOMBRE  = "Actor"
    COLOR   = "#D97757"
    PAGINAS: list[str] = []
    ICONO   = "?"

    def __init__(self, sistema: SistemaCitas):
        self._sistema = sistema

    def paginas(self) -> list[str]:
        return self.PAGINAS

    def __repr__(self):
        return f"{self.__class__.__name__}(rol={self.ROL!r})"


class Usuario(Actor):
    """
    Usuario paciente.
    Paginas: registro, buscar.
    """
    ROL     = "usuario"
    NOMBRE  = "Usuario (Paciente)"
    COLOR   = "#D97757"
    PAGINAS = ["registro", "buscar"]
    ICONO   = "👤"

    def registrar_cita(self, datos: dict) -> dict:
        return self._sistema.registrar_cita(datos)

    def buscar_mi_cita(self, numero_documento: str) -> dict | None:
        return self._sistema.buscar_cita(numero_documento)


class Administrador(Actor):
    """
    Admin recepcionista.
    Paginas: llegada, admin.
    """
    ROL     = "admin"
    NOMBRE  = "Administrador"
    COLOR   = "#7B6FA0"
    PAGINAS = ["llegada", "admin"]
    ICONO   = "🗂️"

    def ver_cola_llegada(self) -> list:
        return self._sistema.citas_llegada()

    def eliminar_cita(self, numero_documento: str) -> bool:
        return self._sistema.eliminar_cita(numero_documento)

    def organizar_por_prioridad(self):
        self._sistema.organizar_por_prioridad()

    def asignar_medico_sala(self, numero_documento: str,
                            medico: str, fecha_cita: str,
                            hora: str, sala: str) -> bool:
        return self._sistema.asignar_medico_sala(
            numero_documento, medico, fecha_cita, hora, sala
        )

    def esta_organizado(self) -> bool:
        return self._sistema.esta_organizado()


class Medico(Actor):
    """
    Medico profesional.
    Paginas: medico.
    """
    ROL     = "medico"
    NOMBRE  = "Medico"
    COLOR   = "#5A8A6A"
    PAGINAS = ["medico"]
    ICONO   = "🩺"

    def ver_citas_asignadas(self) -> list:
        return self._sistema.citas_prioridad()

    def buscar_cita_paciente(self, numero_documento: str) -> dict | None:
        return self._sistema.buscar_cita(numero_documento)
