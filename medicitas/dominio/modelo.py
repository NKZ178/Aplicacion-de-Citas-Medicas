from estructuras.lista_doble import ListaDoble  


class ListaCitas(ListaDoble):
    """
    ListaCitas: hereda ListaDoble (Nodo punteros).
    Relacion: SistemaCitas._colas -> ListaCitas (queue FIFO insertar_final).
    """
    def __init__(self):
        super().__init__()
        self._tamaño = 0

    def insertar_cita(self, cita: dict):
        """
        Cola queue FIFO: insertar_final (cola_llegada).
        """
        self.insertar_final(cita)    
        self._tamaño += 1

    def buscar_por_documento(self, numero_documento: str) -> dict | None:
        actual = self.cabeza                         
        while actual:
            if str(actual.dato.get("numero_documento", "")) == str(numero_documento):
                return actual.dato                   
            actual = actual.siguiente                
        return None                                  

    def eliminar_por_documento(self, numero_documento: str) -> bool:
        actual = self.cabeza
        while actual:
            if str(actual.dato.get("numero_documento", "")) == str(numero_documento):

                if actual.anterior:
                    actual.anterior.siguiente = actual.siguiente
                else:
                    self.cabeza = actual.siguiente

                if actual.siguiente:
                    actual.siguiente.anterior = actual.anterior
                else:
                    self.cola = actual.anterior

                actual.anterior = None
                actual.siguiente = None
                self._tamaño -= 1
                return True

            actual = actual.siguiente
        return False

    def obtener_todas(self) -> list:
        resultado = []
        actual = self.cabeza                         
        while actual:
            resultado.append(actual.dato)
            actual = actual.siguiente                
        return resultado

    def ordenar_por_prioridad(self):
        """
        Bubble Sort descendente por prioridad (P3 primero).
        Intercambia .dato entre nodos (preserva punteros).
        """
        if self.cabeza is None or self.cabeza == self.cola:
            return

        hubo_cambio = True
        while hubo_cambio:
            hubo_cambio = False
            actual = self.cabeza

            while actual and actual.siguiente:
                p_actual = actual.dato.get("prioridad", 99)
                p_siguiente = actual.siguiente.dato.get("prioridad", 99)

                if p_actual < p_siguiente:
                    actual.dato, actual.siguiente.dato = (
                        actual.siguiente.dato,
                        actual.dato,
                    )
                    hubo_cambio = True

                actual = actual.siguiente            

    def copiar(self) -> 'ListaCitas':
        nueva = ListaCitas()
        actual = self.cabeza
        while actual:
            nueva.insertar_cita(dict(actual.dato))   
            actual = actual.siguiente
        return nueva

    def esta_vacia(self) -> bool:
        return self.cabeza is None

    def tamaño(self) -> int:
        return self._tamaño

    def __repr__(self):
        partes = []
        actual = self.cabeza
        while actual:
            nombre = actual.dato.get("nombre", "?")
            partes.append(nombre)
            actual = actual.siguiente
        return " ↔ ".join(partes) if partes else "(lista vacia)"
