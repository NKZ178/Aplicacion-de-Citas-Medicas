class Nodo:
    """
    Nodo base.
    Relacion: anterior/siguiente -> Nodo; dato generico.
    """
    def __init__(self, dato):
        self.dato = dato
        self.siguiente = None
        self.anterior = None


class ListaDoble:
    """
    Lista doble generica.
    Relacion: cabeza/cola -> Nodo.
    Metodos: queue (insertar_final), stack (insertar_inicio).
    """
    def __init__(self):
        self.cabeza = None
        self.cola = None

    def insertar_inicio(self, dato):
        nuevo = Nodo(dato)
        if self.cabeza is None:              
            self.cabeza = nuevo
            self.cola = nuevo
            return
        nuevo.siguiente = self.cabeza        
        self.cabeza.anterior = nuevo         
        self.cabeza = nuevo                  

    def insertar_final(self, dato):
        nuevo = Nodo(dato)
        if self.cabeza is None:              
            self.cabeza = nuevo
            self.cola = nuevo
            return
        nuevo.anterior = self.cola           
        self.cola.siguiente = nuevo          
        self.cola = nuevo                    

    def mostrar_adelante(self):
        actual = self.cabeza
        while actual:
            print(actual.dato)
            actual = actual.siguiente

    def mostrar_atras(self):
        actual = self.cola                   
        while actual:
            print(actual.dato)
            actual = actual.anterior         

    def buscar(self, valor):
        actual = self.cabeza
        while actual:
            if actual.dato == valor:
                return True
            actual = actual.siguiente
        return False

    def eliminar(self, valor):
        actual = self.cabeza
        while actual:
            if actual.dato == valor:
                if actual.anterior:                          
                    actual.anterior.siguiente = actual.siguiente
                else:                                        
                    self.cabeza = actual.siguiente

                if actual.siguiente:                         
                    actual.siguiente.anterior = actual.anterior
                else:                                        
                    self.cola = actual.anterior

                return True
            actual = actual.siguiente
        return False
