# Clean Code Plan

## Objetivo
Agregar docstrings con relaciones nodos/clases, aclarar queue/stack, clean comments.

## Cambios por archivo:

**estructuras/lista_doble.py** (Nodo, ListaDoble - base queue/stack):
- Nodo: 'Relación: anterior/siguiente → Nodo; dato genérico.'
- ListaDoble: 'Relación: cabeza/cola → Nodo. Métodos: queue (insertar_final), stack (insertar_inicio).'

**dominio/modelo.py** (ListaCitas hereda ListaDoble):
- 'Relación: hereda ListaDoble (Nodo punteros). Queue FIFO (insertar_final → cola_llegada).'
- Keep ordenar_por_prioridad (invertido).

**logica/sistema_citas.py** (SistemaCitas):
- 'Relación: _cola_llegada/prioridad → ListaCitas (queues).'
- Queue: registrar_cita (enqueue tail).

**actores/actores.py**:
- 'Relación: _sistema → SistemaCitas. Proxy OO.'

**vista/interfaz.py**:
- No nodos, UI layer → skip comments nodo.

Remove verbose ('POR QUÉ...', long explanations).

¿Aprobar plan? Proceder edits.
