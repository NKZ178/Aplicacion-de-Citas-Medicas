from datetime import date
from dominio.modelo import ListaCitas  


TABLA_PRIORIDADES = {
    1: "Adolescente (13–17)",
    2: "Adulto (18–64)",          
    3: "Niño / Adulto Mayor",     
}


def calcular_edad(fecha_nacimiento: date) -> int:
    hoy  = date.today()
    edad = hoy.year - fecha_nacimiento.year
    if (hoy.month, hoy.day) < (fecha_nacimiento.month, fecha_nacimiento.day):
        edad -= 1
    return max(edad, 0)


def calcular_prioridad(edad: int) -> int:
    if 13 <= edad <= 17:
        return 1    
    elif 18 <= edad <= 64:
        return 2    
    else:
        return 3    


class SistemaCitas:
    """
    SistemaCitas: orquesta flujo.
    Relacion: _cola_llegada/prioridad -> ListaCitas queues.
    """
    def __init__(self):
        self._cola_llegada   = ListaCitas()   
        self._cola_prioridad = ListaCitas()   

        self._contador = 1       
        self._organizado = False  

    def registrar_cita(self, datos: dict) -> dict:
        """
        Usuario -> cola queue FIFO _cola_llegada.insertar_final.
        """
        fecha_nac = datos["fecha_nacimiento"]
        edad      = calcular_edad(fecha_nac)
        prioridad = calcular_prioridad(edad)

        datos["edad"]      = edad
        datos["prioridad"] = prioridad
        datos["codigo"]    = f"C{self._contador:04d}"

        datos.setdefault("medico",     "")
        datos.setdefault("fecha_cita", "")
        datos.setdefault("hora",       "")
        datos.setdefault("sala",       "")

        self._contador   += 1
        self._organizado  = False   

        self._cola_llegada.insertar_cita(datos)
        return datos

    def organizar_por_prioridad(self):
        self._cola_prioridad = self._cola_llegada.copiar()

        self._cola_prioridad.ordenar_por_prioridad()

        self._organizado = True   

    def asignar_medico_sala(self, numero_documento: str,
                            medico: str, fecha_cita: str,
                            hora: str, sala: str) -> bool:
        cita = self._cola_llegada.buscar_por_documento(numero_documento)
        if not cita:
            return False

        # Validar formato fecha YYYY-MM-DD
        try:
            date.fromisoformat(fecha_cita)
        except ValueError:
            return False

        cita["medico"]     = medico
        cita["fecha_cita"] = fecha_cita
        cita["hora"]       = hora
        cita["sala"]       = sala

        cita_p = self._cola_prioridad.buscar_por_documento(numero_documento)
        if cita_p:
            cita_p["medico"]     = medico
            cita_p["fecha_cita"] = fecha_cita
            cita_p["hora"]       = hora
            cita_p["sala"]       = sala

        return True

    def citas_prioridad(self) -> list:
        if not self._organizado:
            return []          
        return self._cola_prioridad.obtener_todas()

    def buscar_cita(self, numero_documento: str) -> dict | None:
        return self._cola_llegada.buscar_por_documento(numero_documento)

    def eliminar_cita(self, numero_documento: str) -> bool:
        eliminado = self._cola_llegada.eliminar_por_documento(numero_documento)
        self._cola_prioridad.eliminar_por_documento(numero_documento)  
        if eliminado:
            self._organizado = False   
        return eliminado

    def citas_llegada(self) -> list:
        return self._cola_llegada.obtener_todas()

    def esta_organizado(self) -> bool:
        return self._organizado

    def total_citas(self) -> int:
        return self._cola_llegada.tamaño()

    def cargar_datos_ejemplo(self):
        ejemplos = [
            {"nombre": "Carlos",      "apellidos": "Rodriguez Mendez",
             "tipo_documento": "CC",  "numero_documento": "1020304050",
             "fecha_nacimiento": date(1949, 5, 15),   
             "eps": "Sura",           "telefono": "3101234567",
             "estado_civil": "Soltero/a",  "escolaridad": "Universidad",},
            {"nombre": "Maria",       "apellidos": "Gonzalez Lopez",
             "tipo_documento": "TI",  "numero_documento": "2030405060",
             "fecha_nacimiento": date(2008, 8, 22),   
             "eps": "Compensar",      "telefono": "3209876543",
             "estado_civil": "Soltero/a", "escolaridad": "Bachillerato",},
            {"nombre": "Juan",        "apellidos": "Perez Vargas",
             "tipo_documento": "CC",  "numero_documento": "3040506070",
             "fecha_nacimiento": date(2004, 3, 10),   
             "eps": "Nueva EPS",      "telefono": "3154321098",
             "estado_civil": "Soltero/a",  "escolaridad": "Universidad",},
            {"nombre": "Valentina",   "apellidos": "Torres Ruiz",
             "tipo_documento": "RC",  "numero_documento": "4050607080",
             "fecha_nacimiento": date(2015, 11, 5),   
             "eps": "Sanitas",        "telefono": "3168765432",
             "estado_civil": "Soltero/a",  "escolaridad": "Primaria",},
            {"nombre": "Alberto",     "apellidos": "Mora Castillo",
             "tipo_documento": "CC",  "numero_documento": "5060708090",
             "fecha_nacimiento": date(1984, 6, 18),   
             "eps": "Famisanar",      "telefono": "3001122334",
             "estado_civil": "Casado/a",  "escolaridad": "Universidad",},
        ]
        for datos in ejemplos:
            self.registrar_cita(datos)
