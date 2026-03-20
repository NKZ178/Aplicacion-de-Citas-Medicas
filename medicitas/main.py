"""
main.py — Punto de entrada de MediCitas
=========================================
Ejecutar con:   python main.py

FLUJO DE ARRANQUE:
  1. Se crea UN SOLO SistemaCitas (contiene la lista enlazada compartida).
  2. Se muestra PantallaBienvenida → el usuario elige su rol.
  3. Se instancia el Actor correspondiente (Usuario / Administrador / Medico).
  4. Se abre App con ese Actor.
  5. Si el usuario pulsa "Cambiar rol", App se cierra y se vuelve al paso 2.
     El SistemaCitas NO se reinicia → los datos persisten entre cambios de rol.

PAQUETES DEL SISTEMA:
  estructuras/    → Nodo + ListaDoble del zip de Python (sin modificar)
  dominio/        → ListaCitas: adapta ListaDoble para citas médicas
  logica/         → SistemaCitas: orquesta el flujo del diagrama
  actores/        → Actor (base), Usuario, Administrador, Medico
  vista/          → PantallaBienvenida + App (GUI tkinter)
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from logica.sistema_citas import SistemaCitas
from vista.interfaz import PantallaBienvenida, App


def main():
    # Un único SistemaCitas para toda la sesión.
    # Todos los actores operan sobre la misma lista enlazada.
    sistema = SistemaCitas()
    sistema.cargar_datos_ejemplo()

    while True:
        # ── Paso 1: selección de rol ──────────────────────────
        bienvenida = PantallaBienvenida(sistema)
        bienvenida.mainloop()

        actor = bienvenida.actor_elegido
        if actor is None:
            break   # cerró la ventana sin elegir → salir

        # ── Paso 2: abrir la app con el rol elegido ───────────
        app = App(actor)
        app.mainloop()
        # Cuando App.destroy() se llama (botón "Cambiar rol"),
        # el bucle vuelve al paso 1 con el mismo sistema.


if __name__ == "__main__":
    main()
