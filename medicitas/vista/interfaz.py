"""
vista/interfaz.py — MediCitas · GUI tkinter
============================================
FLUJO DE INICIO:
  1. Se muestra PantallaBienvenida → el usuario elige su rol
  2. La App principal se abre con el sidebar adaptado a ese rol
  3. Cada página sólo es accesible si el rol la tiene en su lista PAGINAS

CLASES DE ESTA VISTA (en orden de aparición):
  PantallaBienvenida  → ventana de selección de rol (se cierra al elegir)
  App                 → ventana principal; recibe un Actor ya instanciado

CAMBIOS RESPECTO A LA VERSIÓN ANTERIOR:
  · Pantalla de bienvenida con selección de rol
  · Sidebar muestra solo las páginas del rol activo
  · Página Inicio eliminada: sin tarjetas de estadísticas globales
    (el usuario/paciente no debe ver totales ni prioridades ajenas)
  · Las acciones de la GUI pasan por el Actor correspondiente,
    no directamente por SistemaCitas
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from logica import SistemaCitas, TABLA_PRIORIDADES, calcular_prioridad, calcular_edad
from actores.actores import Actor, Usuario, Administrador, Medico


# ╔══════════════════════════════════════════════════════════╗
# ║                    PALETA CLAUDE WARM                    ║
# ╚══════════════════════════════════════════════════════════╝

BG_APP        = "#FAF9F6"
BG_SIDEBAR    = "#EDE9E0"
BG_SIDEBAR2   = "#E4E0D8"
BG_CARD       = "#FFFFFF"
BG_CARD2      = "#F5F3EE"
BG_INPUT      = "#FDFCFA"
BG_INPUT_F    = "#FFFFFF"
BG_ROW_ALT    = "#F8F6F2"
BG_ROW_SEL    = "#FDF1EC"
BG_HOVER      = "#EDE9E0"

TERRA         = "#D97757"
TERRA_H       = "#C46244"
TERRA_SOFT    = "#F5EAE4"
SAGE          = "#5A8A6A"
SAGE_H        = "#4A7459"
SAGE_SOFT     = "#EAF2EE"
AMBER         = "#C8923A"
AMBER_SOFT    = "#FBF3E6"
BRICK         = "#C04E3A"
BRICK_SOFT    = "#F8EEEC"
LAVENDER      = "#7B6FA0"
LAVENDER_SOFT = "#EEE9F8"

TXT_H         = "#2C2520"
TXT_BODY      = "#3D3530"
TXT_SEC       = "#6B6560"
TXT_MUTED     = "#9E9890"
TXT_ON_TERRA  = "#FFFFFF"

BORDER        = "#DDD9D0"

# Prioridades según el diagrama libre
P1_BG = "#FAEAE8"; P1_FG = "#B8382A"
P2_BG = "#EAF0F8"; P2_FG = "#3A6A9A"
P3_BG = "#EBF5EE"; P3_FG = "#3D7A52"
P_BG  = {1: P1_BG, 2: P2_BG, 3: P3_BG}
P_FG  = {1: P1_FG, 2: P2_FG, 3: P3_FG}

FT_HERO  = ("Georgia", 18, "bold")
FT_TITLE = ("Georgia", 13, "bold")
FT_LABEL = ("Segoe UI Semibold", 10)
FT_BODY  = ("Segoe UI", 10)
FT_SMALL = ("Segoe UI", 9)
FT_TINY  = ("Segoe UI", 8)
FT_BTN   = ("Segoe UI Semibold", 10)

# Metadatos de cada página: (icono sidebar, etiqueta sidebar)
INFO_PAGINAS = {
    "registro": ("+",  "Nueva Cita"),
    "llegada":  ("≡",  "Cola de Llegada"),
    "admin":    ("◈",  "Administrador"),
    "medico":   ("✚",  "Vista Médico"),
    "buscar":   ("⌕",  "Consultar Cita"),
}

# Color de acento por rol
COLOR_ROL = {
    "usuario": TERRA,
    "admin":   LAVENDER,
    "medico":  SAGE,
}


# ╔══════════════════════════════════════════════════════════╗
# ║                    HELPERS GLOBALES                      ║
# ╚══════════════════════════════════════════════════════════╝

def btn_primary(parent, text, cmd, color=TERRA, pady_=9, padx_=22) -> tk.Button:
    b = tk.Button(parent, text=text, font=FT_BTN,
                  bg=color, fg=TXT_ON_TERRA, relief="flat",
                  pady=pady_, padx=padx_, cursor="hand2", bd=0,
                  activebackground=TERRA_H, activeforeground=TXT_ON_TERRA,
                  command=cmd)
    hover_c = (SAGE_H    if color == SAGE    else
               AMBER     if color == AMBER   else
               BRICK     if color == BRICK   else
               "#6A5F8F" if color == LAVENDER else TERRA_H)
    b.bind("<Enter>", lambda e: b.config(bg=hover_c))
    b.bind("<Leave>", lambda e: b.config(bg=color))
    return b


def btn_soft(parent, text, cmd, color=TERRA, bg=None) -> tk.Button:
    bg_ = bg or (TERRA_SOFT    if color == TERRA    else
                 SAGE_SOFT     if color == SAGE     else
                 LAVENDER_SOFT if color == LAVENDER else AMBER_SOFT)
    return tk.Button(parent, text=text, font=FT_BTN,
                     bg=bg_, fg=color, relief="flat",
                     pady=7, padx=16, cursor="hand2", bd=0,
                     activebackground=BG_HOVER, activeforeground=color,
                     command=cmd)


def pill(parent, text, fg, bg) -> tk.Label:
    return tk.Label(parent, text=f"  {text}  ",
                    font=("Segoe UI Semibold", 8),
                    bg=bg, fg=fg, pady=3)


# ╔══════════════════════════════════════════════════════════╗
# ║              PANTALLA DE BIENVENIDA / ROL                ║
# ╠══════════════════════════════════════════════════════════╣
# ║  Primera ventana al abrir la app.                        ║
# ║  Muestra tres tarjetas: Usuario, Administrador, Médico.  ║
# ║  Al elegir, instancia el Actor y abre la App principal.  ║
# ╚══════════════════════════════════════════════════════════╝

class PantallaBienvenida(tk.Tk):
    """
    Ventana de selección de rol.

    RESPONSABILIDAD:
      · Mostrar las tres opciones de rol.
      · Instanciar el Actor correcto con el SistemaCitas compartido.
      · Guardar el actor en self.actor_elegido antes de destruirse,
        para que main.py lo pase a App.

    Por qué esta pantalla es una ventana separada (y no una página de App):
      · Antes de saber el rol, la App no sabe qué sidebar construir.
      · Separar la selección de rol evita mostrar páginas prohibidas
        aunque sea por un instante.
    """

    def __init__(self, sistema: SistemaCitas):
        super().__init__()
        self._sistema = sistema
        self.actor_elegido: Actor | None = None

        self.title("MediCitas — Selección de Rol")
        self.geometry("620x480")
        self.resizable(False, False)
        self.configure(bg=BG_APP)

        self.update_idletasks()
        x = (self.winfo_screenwidth()  - 620) // 2
        y = (self.winfo_screenheight() - 480) // 2
        self.geometry(f"620x480+{x}+{y}")
        self._build()

    def _build(self):
        # ── Encabezado ────────────────────────────────────────
        hdr = tk.Frame(self, bg=BG_SIDEBAR)
        hdr.pack(fill="x")
        hdr_inner = tk.Frame(hdr, bg=BG_SIDEBAR, padx=36, pady=28)
        hdr_inner.pack(fill="x")

        logo_row = tk.Frame(hdr_inner, bg=BG_SIDEBAR)
        logo_row.pack(anchor="w")
        ico = tk.Frame(logo_row, bg=TERRA, width=36, height=36)
        ico.pack(side="left"); ico.pack_propagate(False)
        tk.Label(ico, text="+", font=("Georgia", 18, "bold"),
                 bg=TERRA, fg=TXT_ON_TERRA).pack(expand=True)
        tk.Label(logo_row, text="  MediCitas",
                 font=("Georgia", 16, "bold"),
                 bg=BG_SIDEBAR, fg=TXT_H).pack(side="left")
        tk.Label(hdr_inner, text="¿Con qué rol vas a ingresar?",
                 font=FT_BODY, bg=BG_SIDEBAR, fg=TXT_SEC).pack(anchor="w", pady=(8,0))

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

        # ── Tarjetas de rol ────────────────────────────────────
        cards = tk.Frame(self, bg=BG_APP, padx=36, pady=30)
        cards.pack(fill="both", expand=True)

        for cls, color, desc in [
            (Usuario,       TERRA,    "Registrar o consultar\ntu cita médica"),
            (Administrador, LAVENDER, "Gestionar cola, organizar\ny asignar citas"),
            (Medico,        SAGE,     "Ver citas asignadas\nen orden de atención"),
        ]:
            self._tarjeta(cards, cls, color, desc)

        # ── Pie ────────────────────────────────────────────────
        pie = tk.Frame(self, bg=BG_APP, pady=10)
        pie.pack(fill="x", padx=36)
        tk.Label(pie, text="Lista Doblemente Enlazada  ·  v4.0",
                 font=FT_TINY, bg=BG_APP, fg=TXT_MUTED).pack()

    def _tarjeta(self, parent, cls, color, desc):
        soft = (TERRA_SOFT if color == TERRA else
                LAVENDER_SOFT if color == LAVENDER else SAGE_SOFT)

        card = tk.Frame(parent, bg=BG_CARD, cursor="hand2", relief="flat", bd=0)
        card.pack(side="left", expand=True, fill="both", padx=8)
        tk.Frame(card, bg=color, height=4).pack(fill="x")

        inner = tk.Frame(card, bg=BG_CARD, padx=18, pady=18)
        inner.pack(fill="both", expand=True)

        ic = tk.Frame(inner, bg=soft, width=48, height=48)
        ic.pack(anchor="w"); ic.pack_propagate(False)
        tk.Label(ic, text=cls.ICONO, font=("Segoe UI", 20), bg=soft).pack(expand=True)

        tk.Label(inner, text=cls.NOMBRE.split("(")[0].strip(),
                 font=FT_TITLE, bg=BG_CARD, fg=TXT_H).pack(anchor="w", pady=(12,2))
        tk.Label(inner, text=desc, font=FT_TINY, bg=BG_CARD,
                 fg=TXT_SEC, justify="left").pack(anchor="w", pady=(0,14))

        btn_primary(inner, "Ingresar →",
                    lambda c=cls: self._elegir(c),
                    color, pady_=8, padx_=14).pack(anchor="w")

        for w in (card, inner):
            w.bind("<Enter>", lambda e, f=card, s=soft: f.config(bg=s))
            w.bind("<Leave>", lambda e, f=card: f.config(bg=BG_CARD))

    def _elegir(self, cls):
        """Instancia el Actor y cierra esta ventana."""
        self.actor_elegido = cls(self._sistema)
        self.destroy()


# ╔══════════════════════════════════════════════════════════╗
# ║                      APP PRINCIPAL                       ║
# ╠══════════════════════════════════════════════════════════╣
# ║  Recibe un Actor ya instanciado.                         ║
# ║  Sidebar filtrado por actor.paginas().                   ║
# ║  Acciones delegadas al Actor, no a SistemaCitas directo. ║
# ╚══════════════════════════════════════════════════════════╝

class App(tk.Tk):
    """
    Ventana principal de MediCitas.

    RESPONSABILIDAD:
      · Construir sidebar con SÓLO las páginas del rol activo.
      · Construir sólo las páginas que ese rol necesita.
      · Delegar cada acción al Actor (que a su vez llama a SistemaCitas).

    RECIBE:
      actor → instancia de Usuario, Administrador o Medico.
    """

    def __init__(self, actor: Actor):
        super().__init__()
        self._actor   = actor
        self._sistema = actor._sistema
        self._color   = COLOR_ROL.get(actor.ROL, TERRA)

        self.title(f"MediCitas — {actor.NOMBRE}")
        self.geometry("1300x760")
        self.minsize(1050, 640)
        self.configure(bg=BG_APP)
        self.resizable(True, True)

        self.update_idletasks()
        x = (self.winfo_screenwidth()  - 1300) // 2
        y = (self.winfo_screenheight() -  760) // 2
        self.geometry(f"1300x760+{x}+{y}")

        self._setup_style()
        self._build_layout()

        primera = actor.paginas()[0] if actor.paginas() else "registro"
        self.mostrar_pagina(primera)

    # ════════════════════════════════════════════════════
    # ESTILO TTK
    # ════════════════════════════════════════════════════

    def _setup_style(self):
        s = ttk.Style(); s.theme_use("clam")
        s.configure("W.Treeview",
                    background=BG_CARD, fieldbackground=BG_CARD,
                    foreground=TXT_BODY, rowheight=30,
                    font=FT_SMALL, borderwidth=0, relief="flat")
        s.configure("W.Treeview.Heading",
                    background=BG_CARD2, foreground=TXT_SEC,
                    font=("Segoe UI Semibold", 9), relief="flat",
                    borderwidth=0, padding=(8,7))
        s.map("W.Treeview",
              background=[("selected", BG_ROW_SEL)],
              foreground=[("selected", TXT_H)])
        for orient in ("Vertical", "Horizontal"):
            s.configure(f"W.{orient}.TScrollbar",
                        background=BG_CARD2, troughcolor=BG_APP,
                        arrowcolor=TXT_MUTED, borderwidth=0,
                        width=7 if orient=="Vertical" else 5)
        s.configure("W.TCombobox",
                    background=BG_INPUT, foreground=TXT_BODY,
                    fieldbackground=BG_INPUT,
                    selectbackground=TERRA_SOFT, selectforeground=TXT_H,
                    arrowcolor=TXT_SEC, borderwidth=1, relief="solid", padding=6)
        s.map("W.TCombobox",
              fieldbackground=[("readonly", BG_INPUT)],
              foreground=[("readonly", TXT_BODY)])

    # ════════════════════════════════════════════════════
    # LAYOUT
    # ════════════════════════════════════════════════════

    def _build_layout(self):
        # ── Sidebar ──────────────────────────────────────
        self.sidebar = tk.Frame(self, bg=BG_SIDEBAR, width=224)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo + nombre del rol activo
        logo_f = tk.Frame(self.sidebar, bg=BG_SIDEBAR, padx=20, pady=22)
        logo_f.pack(fill="x")
        logo_row = tk.Frame(logo_f, bg=BG_SIDEBAR); logo_row.pack(anchor="w")
        ico = tk.Frame(logo_row, bg=self._color, width=32, height=32)
        ico.pack(side="left"); ico.pack_propagate(False)
        tk.Label(ico, text="+", font=("Georgia", 16, "bold"),
                 bg=self._color, fg=TXT_ON_TERRA).pack(expand=True)
        tk.Label(logo_row, text="  MediCitas",
                 font=("Georgia", 13, "bold"),
                 bg=BG_SIDEBAR, fg=TXT_H).pack(side="left")
        tk.Label(logo_f, text=self._actor.NOMBRE,
                 font=FT_TINY, bg=BG_SIDEBAR,
                 fg=self._color).pack(anchor="w", pady=(5,0))

        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(fill="x", padx=18, pady=4)
        tk.Label(self.sidebar, text="NAVEGACIÓN",
                 font=("Segoe UI Semibold", 7), bg=BG_SIDEBAR,
                 fg=TXT_MUTED).pack(anchor="w", padx=20, pady=(10,4))

        # Sólo las páginas del rol
        self._nav: dict[str, tuple] = {}
        for key in self._actor.paginas():
            ico_t, label = INFO_PAGINAS.get(key, ("·", key))
            row  = tk.Frame(self.sidebar, bg=BG_SIDEBAR, cursor="hand2")
            row.pack(fill="x", padx=10, pady=1)
            inn  = tk.Frame(row, bg=BG_SIDEBAR, padx=14, pady=9); inn.pack(fill="x")
            il   = tk.Label(inn, text=ico_t, font=("Segoe UI", 12),
                            bg=BG_SIDEBAR, fg=TXT_MUTED, width=2); il.pack(side="left")
            tl   = tk.Label(inn, text=label, font=FT_BODY,
                            bg=BG_SIDEBAR, fg=TXT_SEC, anchor="w")
            tl.pack(side="left", padx=(8,0))
            self._nav[key] = (row, inn, il, tl)
            for w in (row, inn, il, tl):
                w.bind("<Button-1>", lambda e, k=key: self.mostrar_pagina(k))
                w.bind("<Enter>",    lambda e, t=(row,inn,il,tl): self._nav_hover(*t,True))
                w.bind("<Leave>",    lambda e, t=(row,inn,il,tl): self._nav_hover(*t,False))

        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(fill="x", padx=18, pady=10)

        # Footer con botón de cambio de rol
        foot = tk.Frame(self.sidebar, bg=BG_SIDEBAR, padx=16, pady=12)
        foot.pack(side="bottom", fill="x")
        tk.Label(foot, text="Lista Doblemente Enlazada",
                 font=FT_TINY, bg=BG_SIDEBAR, fg=TXT_MUTED).pack(anchor="w")
        tk.Label(foot, text="v4.0  ·  Diagrama libre",
                 font=FT_TINY, bg=BG_SIDEBAR, fg=TXT_MUTED).pack(anchor="w", pady=(0,8))
        btn_soft(foot, "⇄  Cambiar rol", self._cambiar_rol,
                 self._color).pack(fill="x")

        # ── Contenido ─────────────────────────────────────
        self.contenido = tk.Frame(self, bg=BG_APP)
        self.contenido.pack(side="right", fill="both", expand=True)

        constructores = {
            "registro": self._build_registro,
            "llegada":  self._build_llegada,
            "admin":    self._build_admin,
            "medico":   self._build_medico,
            "buscar":   self._build_buscar,
        }
        self._paginas: dict[str, tk.Frame] = {}
        for key in self._actor.paginas():
            if key in constructores:
                self._paginas[key] = constructores[key]()

    def _cambiar_rol(self):
        """Cierra la App. main.py relanza PantallaBienvenida."""
        self.destroy()

    def _nav_hover(self, row, inn, il, tl, on):
        if getattr(row, "_sel", False): return
        bg_ = BG_SIDEBAR2 if on else BG_SIDEBAR
        for w in (row, inn): w.config(bg=bg_)
        il.config(bg=bg_, fg=TXT_H if on else TXT_MUTED)
        tl.config(bg=bg_, fg=TXT_H if on else TXT_SEC)

    def mostrar_pagina(self, nombre: str):
        if nombre not in self._paginas: return
        soft = (TERRA_SOFT if self._color==TERRA else
                LAVENDER_SOFT if self._color==LAVENDER else SAGE_SOFT)
        for key, (row, inn, il, tl) in self._nav.items():
            sel = (key == nombre); row._sel = sel
            if sel:
                for w in (row, inn): w.config(bg=soft)
                il.config(bg=soft, fg=self._color)
                tl.config(bg=soft, fg=self._color, font=("Segoe UI Semibold", 10))
            else:
                for w in (row, inn): w.config(bg=BG_SIDEBAR)
                il.config(bg=BG_SIDEBAR, fg=TXT_MUTED)
                tl.config(bg=BG_SIDEBAR, fg=TXT_SEC, font=FT_BODY)
        for p in self._paginas.values(): p.place_forget()
        self._paginas[nombre].place(relx=0, rely=0, relwidth=1, relheight=1)
        refresh = {"llegada": self._refresh_llegada,
                   "admin":   self._refresh_admin,
                   "medico":  self._refresh_medico}
        if nombre in refresh: refresh[nombre]()

    # ════════════════════════════════════════════════════
    # HELPERS DE DISEÑO
    # ════════════════════════════════════════════════════

    def _topbar(self, parent, titulo, subtitulo="", acento=None):
        acento = acento or self._color
        bar = tk.Frame(parent, bg=BG_APP, padx=30, pady=22); bar.pack(fill="x")
        acc = tk.Frame(bar, bg=acento, width=4)
        acc.pack(side="left", fill="y", padx=(0,14)); acc.pack_propagate(False)
        txt = tk.Frame(bar, bg=BG_APP); txt.pack(side="left", fill="x", expand=True)
        tk.Label(txt, text=titulo, font=FT_HERO, bg=BG_APP, fg=TXT_H).pack(anchor="w")
        if subtitulo:
            tk.Label(txt, text=subtitulo, font=FT_SMALL,
                     bg=BG_APP, fg=TXT_MUTED).pack(anchor="w", pady=(2,0))
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=30)

    def _make_table(self, parent, cols, height=16):
        wrap = tk.Frame(parent, bg=BG_APP, bd=0)
        tree = ttk.Treeview(wrap, columns=cols, show="headings",
                            style="W.Treeview", height=height, selectmode="browse")
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview,
                            style="W.Vertical.TScrollbar")
        hsb = ttk.Scrollbar(wrap, orient="horizontal", command=tree.xview,
                            style="W.Horizontal.TScrollbar")
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        wrap.rowconfigure(0, weight=1); wrap.columnconfigure(0, weight=1)
        tree.tag_configure("alt",  background=BG_ROW_ALT)
        tree.tag_configure("norm", background=BG_CARD)
        tree.tag_configure("p1",   background=P1_BG, foreground=P1_FG)
        tree.tag_configure("p2",   background=P2_BG, foreground=P2_FG)
        tree.tag_configure("p3",   background=P3_BG, foreground=P3_FG)
        return wrap, tree

    def _fill_table(self, tree, citas):
        for item in tree.get_children(): tree.delete(item)
        for i, c in enumerate(citas):
            p   = c.get("prioridad", 0)
            tag = f"p{p}" if p in (1,2,3) else ("alt" if i%2 else "norm")
            tree.insert("", "end", tags=(tag,), values=(
                c.get("codigo","-"),
                f"{c['nombre']} {c['apellidos']}",
                c.get("tipo_documento","-"),
                c.get("numero_documento","-"),
                f"{c['edad']} años",
                f"P{p}  {TABLA_PRIORIDADES.get(p,'?')}",
                c.get("eps","-"),
                c.get("telefono","-"),
            ))

    def _entry(self, parent) -> tk.Entry:
        e = tk.Entry(parent, font=FT_BODY, bg=BG_INPUT, fg=TXT_BODY,
                     insertbackground=self._color, relief="solid", bd=1,
                     highlightthickness=1, highlightbackground=BORDER,
                     highlightcolor=self._color)
        e.pack(fill="x", ipady=7)
        e.bind("<FocusIn>",  lambda ev: e.config(bg=BG_INPUT_F, highlightbackground=self._color))
        e.bind("<FocusOut>", lambda ev: e.config(bg=BG_INPUT,   highlightbackground=BORDER))
        return e

    def _combo(self, parent, values) -> ttk.Combobox:
        c = ttk.Combobox(parent, values=values, state="readonly",
                         font=FT_BODY, style="W.TCombobox")
        c.pack(fill="x", ipady=4); return c

    def _field(self, parent, label) -> tk.Frame:
        f = tk.Frame(parent, bg=BG_APP)
        tk.Label(f, text=label, font=FT_LABEL,
                 bg=BG_APP, fg=TXT_SEC).pack(anchor="w", pady=(0,3))
        return f

    def _section(self, parent, text, color=None):
        color = color or self._color
        f = tk.Frame(parent, bg=BG_APP, pady=3); f.pack(fill="x")
        row = tk.Frame(f, bg=BG_APP); row.pack(anchor="w")
        tk.Frame(row, bg=color, width=3, height=18).pack(side="left")
        tk.Label(row, text=f"  {text}", font=("Segoe UI Semibold", 9),
                 bg=BG_APP, fg=color).pack(side="left")
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", pady=(5,8))

    def _ventana_ficha(self, cita: dict):
        p = cita.get("prioridad", 0)
        fg_p = P_FG.get(p, TERRA); bg_p = P_BG.get(p, TERRA_SOFT)
        win = tk.Toplevel(self)
        win.title(f"Ficha — {cita['nombre']} {cita['apellidos']}")
        win.geometry("520x640"); win.configure(bg=BG_APP)
        win.grab_set(); win.resizable(False, False)

        hdr = tk.Frame(win, bg=BG_SIDEBAR, padx=24, pady=20); hdr.pack(fill="x")
        top = tk.Frame(hdr, bg=BG_SIDEBAR); top.pack(fill="x")
        tk.Label(top, text="Ficha Médica", font=FT_TITLE,
                 bg=BG_SIDEBAR, fg=TXT_H).pack(side="left")
        pill(top, f"P{p}  {TABLA_PRIORIDADES.get(p,'?')}", fg_p, bg_p).pack(side="right")
        tk.Label(hdr, text=f"{cita['nombre']} {cita['apellidos']}",
                 font=("Georgia", 15, "bold"), bg=BG_SIDEBAR, fg=fg_p).pack(anchor="w", pady=(8,0))
        tk.Label(hdr, text=f"Código: {cita.get('codigo','-')}",
                 font=FT_TINY, bg=BG_SIDEBAR, fg=TXT_MUTED).pack(anchor="w")
        tk.Frame(hdr, bg=fg_p, height=2).pack(fill="x", pady=(12,0))

        body = tk.Frame(win, bg=BG_APP, padx=24, pady=18); body.pack(fill="both", expand=True)
        for lbl, val in [
            ("Documento",    f"{cita.get('tipo_documento','-')}: {cita.get('numero_documento','-')}"),
            ("Edad",         f"{cita.get('edad','-')} años"),
            ("Fecha nac.",   str(cita.get("fecha_nacimiento","-"))),
            ("EPS",          cita.get("eps","-")),
            ("Teléfono",     cita.get("telefono","-")),
            ("Correo",       cita.get("correo") or "—"),
            ("Dirección",    cita.get("direccion") or "—"),
            ("Estado civil", cita.get("estado_civil") or "—"),
            ("Escolaridad",  cita.get("escolaridad") or "—"),
            ("Médico",       cita.get("medico") or "Sin asignar"),
            ("Fecha cita",   cita.get("fecha_cita") or "Sin asignar"),
            ("Hora",         cita.get("hora") or "Sin asignar"),
            ("Sala",         cita.get("sala") or "Sin asignar"),
        ]:
            row = tk.Frame(body, bg=BG_CARD2, padx=14, pady=7); row.pack(fill="x", pady=2)
            tk.Label(row, text=lbl, font=FT_LABEL,
                     bg=BG_CARD2, fg=TXT_MUTED, width=14, anchor="w").pack(side="left")
            tk.Label(row, text=val, font=FT_BODY,
                     bg=BG_CARD2, fg=TXT_BODY).pack(side="left", padx=(8,0))
        btn_primary(body, "  Cerrar  ", win.destroy,
                    BRICK, pady_=8, padx_=20).pack(anchor="e", pady=(14,0))

    # ════════════════════════════════════════════════════
    # PÁGINA: REGISTRO (ROL: Usuario)
    # El paciente llena el formulario del diagrama.
    # → self._actor.registrar_cita() → insertar_final() del zip
    # ════════════════════════════════════════════════════

    def _build_registro(self) -> tk.Frame:
        frame = tk.Frame(self.contenido, bg=BG_APP)
        self._topbar(frame, "Nueva Cita Médica",
                     "Complete todos los campos — los marcados con * son obligatorios")

        cw = tk.Frame(frame, bg=BG_APP); cw.pack(fill="both", expand=True)
        canvas = tk.Canvas(cw, bg=BG_APP, highlightthickness=0)
        vsb = ttk.Scrollbar(cw, orient="vertical", command=canvas.yview,
                            style="W.Vertical.TScrollbar")
        form = tk.Frame(canvas, bg=BG_APP, padx=30, pady=8)
        form.bind("<Configure>",
                  lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=form, anchor="nw")
        canvas.configure(yscrollcommand=vsb.set)
        canvas.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        canvas.bind_all("<MouseWheel>",
                        lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

        self._flds: dict[str, tk.Widget] = {}

        self._section(form, "DATOS PERSONALES")
        r1 = tk.Frame(form, bg=BG_APP); r1.pack(fill="x", pady=4)
        r1.columnconfigure((0,1), weight=1)
        for col, lbl, key in [(0,"Nombre *","nombre"),(1,"Apellidos *","apellidos")]:
            f = self._field(r1, lbl)
            f.grid(row=0, column=col, sticky="ew",
                   padx=(0,8) if col==0 else (0,0), pady=2)
            self._flds[key] = self._entry(f)

        r2 = tk.Frame(form, bg=BG_APP); r2.pack(fill="x", pady=4)
        r2.columnconfigure((0,1), weight=1)
        f3 = self._field(r2, "Tipo de Documento *")
        f3.grid(row=0, column=0, sticky="ew", padx=(0,8), pady=2)
        self._flds["tipo_documento"] = self._combo(f3, [
            "CC - Cédula de Ciudadanía","TI - Tarjeta de Identidad",
            "CE - Cédula de Extranjería","PA - Pasaporte","RC - Registro Civil"])
        f4 = self._field(r2, "N° Documento *")
        f4.grid(row=0, column=1, sticky="ew", pady=2)
        self._flds["numero_documento"] = self._entry(f4)

        r3 = tk.Frame(form, bg=BG_APP); r3.pack(fill="x", pady=4)
        r3.columnconfigure((0,1), weight=1)
        fecha_out = self._field(r3, "Fecha de Nacimiento *")
        fecha_out.grid(row=0, column=0, sticky="ew", padx=(0,8), pady=2)
        fecha_in = tk.Frame(fecha_out, bg=BG_APP); fecha_in.pack(fill="x")
        for sk, ph, vals, w_ in [
            ("dia","Día",[str(d).zfill(2) for d in range(1,32)],6),
            ("mes","Mes",["01-Ene","02-Feb","03-Mar","04-Abr","05-May","06-Jun",
                          "07-Jul","08-Ago","09-Sep","10-Oct","11-Nov","12-Dic"],10),
            ("año","Año",[str(a) for a in range(date.today().year,1919,-1)],8),
        ]:
            c = ttk.Combobox(fecha_in, values=vals, state="readonly",
                             font=FT_BODY, style="W.TCombobox", width=w_)
            c.set(ph); c.pack(side="left", padx=(0,5), ipady=4)
            self._flds[sk] = c
        f5 = self._field(r3, "Estado Civil")
        f5.grid(row=0, column=1, sticky="ew", pady=2)
        self._flds["estado_civil"] = self._combo(f5,
            ["Soltero/a","Casado/a","Unión Libre","Divorciado/a","Viudo/a"])

        self._section(form, "INFORMACIÓN DE SALUD", SAGE)
        r4 = tk.Frame(form, bg=BG_APP); r4.pack(fill="x", pady=4)
        r4.columnconfigure((0,1), weight=1)
        f6 = self._field(r4, "EPS *"); f6.grid(row=0, column=0, sticky="ew", padx=(0,8), pady=2)
        self._flds["eps"] = self._combo(f6,
            ["Sura","Compensar","Nueva EPS","Sanitas","Coomeva",
             "Famisanar","Salud Total","Aliansalud","Coosalud","Otra"])
        f7 = self._field(r4, "Escolaridad"); f7.grid(row=0, column=1, sticky="ew", pady=2)
        self._flds["escolaridad"] = self._combo(f7,
            ["Sin escolaridad","Primaria","Bachillerato",
             "Técnico/Tecnólogo","Universidad","Posgrado"])

        self._section(form, "INFORMACIÓN DE CONTACTO", LAVENDER)
        r5 = tk.Frame(form, bg=BG_APP); r5.pack(fill="x", pady=4)
        r5.columnconfigure((0,1), weight=1)
        f8 = self._field(r5, "Teléfono *"); f8.grid(row=0, column=0, sticky="ew", padx=(0,8), pady=2)
        self._flds["telefono"] = self._entry(f8)
        f9 = self._field(r5, "Correo Electrónico"); f9.grid(row=0, column=1, sticky="ew", pady=2)
        self._flds["correo"] = self._entry(f9)
        r6 = tk.Frame(form, bg=BG_APP); r6.pack(fill="x", pady=4)
        f10 = self._field(r6, "Dirección"); f10.pack(fill="x")
        self._flds["direccion"] = self._entry(f10)

        br = tk.Frame(form, bg=BG_APP, pady=22); br.pack(fill="x")
        btn_primary(br, "✓  Registrar Cita", self._accion_registrar,
                    SAGE, pady_=10, padx_=26).pack(side="left", padx=(0,10))
        btn_soft(br, "⟳  Limpiar formulario", self._limpiar_form,
                 self._color).pack(side="left")
        return frame

    def _accion_registrar(self):
        errores = []
        nombre    = self._flds["nombre"].get().strip()
        apellidos = self._flds["apellidos"].get().strip()
        tipo_doc  = self._flds["tipo_documento"].get()
        num_doc   = self._flds["numero_documento"].get().strip()
        dia       = self._flds["dia"].get()
        mes       = self._flds["mes"].get()
        año       = self._flds["año"].get()
        eps       = self._flds["eps"].get()
        telefono  = self._flds["telefono"].get().strip()

        if not nombre:    errores.append("• Nombre")
        if not apellidos: errores.append("• Apellidos")
        if not tipo_doc:  errores.append("• Tipo de documento")
        if not num_doc:   errores.append("• Número de documento")
        if dia in ("Día","") or mes in ("Mes","") or año in ("Año",""):
            errores.append("• Fecha de nacimiento")
        if not eps:       errores.append("• EPS")
        if not telefono:  errores.append("• Teléfono")
        if errores:
            messagebox.showerror("Campos faltantes",
                                 "Por favor complete:\n"+"\n".join(errores)); return

        if self._sistema.buscar_cita(num_doc):
            messagebox.showerror("Duplicado",
                                 f"Ya existe una cita con el documento:\n{num_doc}"); return
        try:
            d=int(dia); m=int(mes.split("-")[0]); a=int(año)
            fecha_nac = date(a, m, d)
            if fecha_nac > date.today(): raise ValueError
        except Exception:
            messagebox.showerror("Fecha inválida", "La fecha no es válida."); return

        datos = {
            "nombre": nombre, "apellidos": apellidos,
            "tipo_documento": tipo_doc.split(" - ")[0],
            "numero_documento": num_doc, "fecha_nacimiento": fecha_nac,
            "eps": eps, "telefono": telefono,
            "correo":       self._flds["correo"].get().strip(),
            "direccion":    self._flds["direccion"].get().strip(),
            "estado_civil": self._flds["estado_civil"].get(),
            "escolaridad":  self._flds["escolaridad"].get(),
        }
        # ← Actor.registrar_cita() → SistemaCitas → insertar_final() del zip
        cita = self._actor.registrar_cita(datos)
        self._limpiar_form()
        messagebox.showinfo("Cita registrada",
            f"Código:    {cita['codigo']}\n"
            f"Paciente:  {cita['nombre']} {cita['apellidos']}\n"
            f"Edad:      {cita['edad']} años\n\n"
            f"Su cita fue registrada.\nPronto el administrador le asignará médico y sala.")

    def _limpiar_form(self):
        for k, w in self._flds.items():
            if isinstance(w, tk.Entry):       w.delete(0, tk.END)
            elif isinstance(w, ttk.Combobox): w.set("")
        self._flds["dia"].set("Día"); self._flds["mes"].set("Mes"); self._flds["año"].set("Año")

    # ════════════════════════════════════════════════════
    # PÁGINA: COLA DE LLEGADA (ROL: Administrador)
    # Vista FIFO de citas. Permite eliminar.
    # → self._actor.ver_cola_llegada() / eliminar_cita()
    # ════════════════════════════════════════════════════

    def _build_llegada(self) -> tk.Frame:
        frame = tk.Frame(self.contenido, bg=BG_APP)
        self._topbar(frame, "Cola de Llegada",
                     "Citas en orden FIFO — tal como fueron registradas")

        bar = tk.Frame(frame, bg=BG_APP, padx=30, pady=10); bar.pack(fill="x")
        btn_primary(bar, "↻  Actualizar", self._refresh_llegada,
                    self._color, pady_=7, padx_=14).pack(side="left", padx=(0,8))
        btn_primary(bar, "✕  Eliminar seleccionada",
                    self._eliminar_seleccionada, BRICK,
                    pady_=7, padx_=12).pack(side="left")
        self._lbl_total_l = tk.Label(bar, text="0 citas",
                                     font=FT_LABEL, bg=BG_APP, fg=TXT_MUTED)
        self._lbl_total_l.pack(side="right")

        cols = ("Código","Paciente","Tipo","Documento","Edad","Prioridad","EPS","Teléfono")
        tf, self._tabla_llegada = self._make_table(frame, cols, 18)
        for col, w in zip(cols, [72,185,65,115,72,185,90,100]):
            self._tabla_llegada.heading(col, text=col)
            self._tabla_llegada.column(col, width=w, anchor="center")
        tf.pack(fill="both", expand=True, padx=30, pady=(4,10))

        leg = tk.Frame(frame, bg=BG_APP, padx=30, pady=6); leg.pack(fill="x")
        for txt, fg_c, bg_c in [
            ("P1  Adolescente (13–17)", P1_FG, P1_BG),
            ("P2  Adulto (18–64)",       P2_FG, P2_BG),
            ("P3  Niño / Adulto Mayor",  P3_FG, P3_BG),
        ]:
            pill(leg, txt, fg_c, bg_c).pack(side="left", padx=4)
        return frame

    def _refresh_llegada(self):
        # ← Administrador.ver_cola_llegada() → obtener_todas() sobre la lista del zip
        citas = self._actor.ver_cola_llegada()
        self._fill_table(self._tabla_llegada, citas)
        self._lbl_total_l.config(text=f"{len(citas)} citas")

    def _eliminar_seleccionada(self):
        sel = self._tabla_llegada.selection()
        if not sel:
            messagebox.showwarning("Sin selección","Seleccione una cita."); return
        vals = self._tabla_llegada.item(sel[0])["values"]
        num_doc = str(vals[3]); nombre = vals[1]
        if messagebox.askyesno("Confirmar",
                               f"¿Eliminar la cita de {nombre}?\nDoc: {num_doc}"):
            # ← Administrador.eliminar_cita() → eliminar_por_documento() del zip
            if self._actor.eliminar_cita(num_doc):
                messagebox.showinfo("Eliminada","Cita eliminada correctamente.")
                self._refresh_llegada()

    # ════════════════════════════════════════════════════
    # PÁGINA: ADMINISTRADOR (ROL: Administrador)
    # Paso 1 Organizar (Bubble Sort) · Paso 2 Asignar
    # ════════════════════════════════════════════════════

    def _build_admin(self) -> tk.Frame:
        frame = tk.Frame(self.contenido, bg=BG_APP)
        self._topbar(frame, "Panel Administrador",
                     "Paso 1: Organizar  ·  Paso 2: Asignar médico y sala", LAVENDER)

        bar = tk.Frame(frame, bg=BG_APP, padx=30, pady=10); bar.pack(fill="x")
        btn_primary(bar, "⇅  Organizar por Prioridad",
                    self._accion_ordenar, LAVENDER, pady_=8, padx_=22).pack(side="left", padx=(0,10))
        btn_primary(bar, "🩺  Asignar Médico / Sala",
                    self._accion_asignar_medico, AMBER, pady_=8, padx_=16).pack(side="left", padx=(0,10))
        btn_soft(bar, "↻  Actualizar", self._refresh_admin, LAVENDER).pack(side="left")
        self._lbl_ord = tk.Label(bar,
                                 text="Sin organizar — el médico no puede ver citas",
                                 font=FT_LABEL, bg=BG_APP, fg=BRICK)
        self._lbl_ord.pack(side="right")

        info = tk.Frame(frame, bg=LAVENDER_SOFT, padx=16, pady=8)
        info.pack(fill="x", padx=30, pady=(0,8))
        tk.Label(info,
                 text="ℹ  FLUJO: organizar → asignar médico/sala → el médico puede ver.",
                 font=FT_TINY, bg=LAVENDER_SOFT, fg=LAVENDER).pack(anchor="w")

        cols = ("Turno","Código","Paciente","Edad","Prioridad","Médico","Hora","Sala","Doc.")
        tf, self._tabla_admin = self._make_table(frame, cols, 18)
        for col, w in zip(cols, [50,68,175,70,175,130,75,75,120]):
            self._tabla_admin.heading(col, text=col)
            self._tabla_admin.column(col, width=w, anchor="center")
        tf.pack(fill="both", expand=True, padx=30, pady=(0,10))
        return frame

    def _accion_ordenar(self):
        if self._sistema.total_citas() == 0:
            messagebox.showwarning("Sin citas","No hay citas para organizar."); return
        # ← Administrador.organizar_por_prioridad() → Bubble Sort en lista del zip
        self._actor.organizar_por_prioridad()
        self._refresh_admin()
        self._lbl_ord.config(text="✓  Organizado — el médico ya puede ver citas", fg=SAGE)
        citas = self._sistema.citas_prioridad()
        resumen = "\n".join(
            f"  {i+1}. {c['nombre']} {c['apellidos']}  "
            f"(P{c['prioridad']} — {TABLA_PRIORIDADES[c['prioridad']]})"
            for i, c in enumerate(citas))
        messagebox.showinfo("Citas organizadas",
                            f"Se ordenaron {len(citas)} citas:\n\n{resumen}")

    def _accion_asignar_medico(self):
        if not self._actor.esta_organizado():
            messagebox.showwarning("Paso requerido",
                "Primero organice las citas por prioridad."); return
        sel = self._tabla_admin.selection()
        if not sel:
            messagebox.showwarning("Sin selección","Seleccione una cita."); return
        vals = self._tabla_admin.item(sel[0])["values"]
        num_doc = str(vals[8]); nombre = vals[2]

        win = tk.Toplevel(self)
        win.title(f"Asignar — {nombre}")
        win.geometry("420x400"); win.configure(bg=BG_APP)
        win.grab_set(); win.resizable(True, True)
        win.minsize(360, 320)

        # ── Encabezado fijo (no scrollea) ─────────────────────
        hdr = tk.Frame(win, bg=LAVENDER_SOFT, padx=20, pady=14); hdr.pack(fill="x")
        tk.Label(hdr, text="Asignar Médico / Sala",
                 font=FT_TITLE, bg=LAVENDER_SOFT, fg=LAVENDER).pack(anchor="w")
        tk.Label(hdr, text=f"Paciente: {nombre}",
                 font=FT_BODY, bg=LAVENDER_SOFT, fg=TXT_SEC).pack(anchor="w")

        # ── Área scrolleable con canvas ───────────────────────
        # Por qué canvas aquí: si la pantalla es pequeña o el usuario
        # reduce la ventana, el botón "Guardar" queda oculto sin scroll.
        wrap = tk.Frame(win, bg=BG_APP); wrap.pack(fill="both", expand=True)

        canvas_asig = tk.Canvas(wrap, bg=BG_APP, highlightthickness=0)
        vsb_asig = ttk.Scrollbar(wrap, orient="vertical",
                                 command=canvas_asig.yview,
                                 style="W.Vertical.TScrollbar")
        canvas_asig.configure(yscrollcommand=vsb_asig.set)
        canvas_asig.pack(side="left", fill="both", expand=True)
        vsb_asig.pack(side="right", fill="y")

        # Frame interior que contiene los campos y el botón
        body = tk.Frame(canvas_asig, bg=BG_APP, padx=20, pady=14)
        body_id = canvas_asig.create_window((0, 0), window=body, anchor="nw")

        # Ajustar scrollregion y ancho del frame interior al redimensionar
        def _on_body_configure(e):
            canvas_asig.configure(scrollregion=canvas_asig.bbox("all"))

        def _on_canvas_configure(e):
            canvas_asig.itemconfig(body_id, width=e.width)

        body.bind("<Configure>", _on_body_configure)
        canvas_asig.bind("<Configure>", _on_canvas_configure)

        # Scroll con rueda del ratón dentro de la ventana
        def _scroll_win(e):
            canvas_asig.yview_scroll(-1 * (e.delta // 120), "units")
        win.bind("<MouseWheel>", _scroll_win)

        # ── Campos del formulario ─────────────────────────────
        campos_asig = {}
        for lbl, key, ej in [
            ("Médico *",     "medico",     "Dr. Juan Pérez"),
            ("Fecha cita *", "fecha_cita", "2025-06-15"),
            ("Hora *",       "hora",       "09:30"),
            ("Sala *",       "sala",       "Consultorio 3"),
        ]:
            f = tk.Frame(body, bg=BG_APP); f.pack(fill="x", pady=5)
            tk.Label(f, text=lbl, font=FT_LABEL, bg=BG_APP, fg=TXT_SEC).pack(anchor="w")
            e = tk.Entry(f, font=FT_BODY, bg=BG_INPUT, fg=TXT_BODY,
                         relief="solid", bd=1, highlightthickness=1,
                         highlightbackground=BORDER, highlightcolor=LAVENDER)
            e.pack(fill="x", ipady=6); e.insert(0, ej)
            e.bind("<FocusIn>",  lambda ev, en=e: en.config(highlightbackground=LAVENDER))
            e.bind("<FocusOut>", lambda ev, en=e: en.config(highlightbackground=BORDER))
            campos_asig[key] = e

        # Separador visual antes del botón
        tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=(14, 0))

        def confirmar():
            v = {k: en.get().strip() for k, en in campos_asig.items()}
            if not all(v.values()):
                messagebox.showerror("Campos vacíos","Todos son obligatorios.",parent=win); return
            # ← Administrador.asignar_medico_sala() → actualiza ambas listas del zip
            ok = self._actor.asignar_medico_sala(
                num_doc, v["medico"], v["fecha_cita"], v["hora"], v["sala"])
            if ok:
                win.destroy(); self._refresh_admin()
                messagebox.showinfo("Guardado", f"Médico asignado a {nombre}.")
            else:
                messagebox.showerror("Error","No se encontró la cita.",parent=win)

        # Botón SIEMPRE visible dentro del área scrolleable
        btn_row = tk.Frame(body, bg=BG_APP, pady=14); btn_row.pack(fill="x")
        btn_primary(btn_row, "✓  Guardar asignación", confirmar,
                    LAVENDER, pady_=10, padx_=20).pack(side="left")
        btn_soft(btn_row, "Cancelar", win.destroy,
                 BRICK, bg=BRICK_SOFT).pack(side="left", padx=(10, 0))

    def _refresh_admin(self):
        citas = self._sistema.citas_prioridad()
        for item in self._tabla_admin.get_children(): self._tabla_admin.delete(item)
        if not citas:
            self._lbl_ord.config(
                text="Sin organizar — el médico no puede ver citas", fg=BRICK); return
        for i, c in enumerate(citas):
            p = c.get("prioridad",0)
            self._tabla_admin.insert("","end",tags=(f"p{p}",),values=(
                i+1, c.get("codigo","-"),
                f"{c['nombre']} {c['apellidos']}",
                f"{c['edad']} años",
                f"P{p}  {TABLA_PRIORIDADES.get(p,'?')}",
                c.get("medico") or "Sin asignar",
                c.get("hora")   or "—",
                c.get("sala")   or "—",
                c.get('numero_documento'),
            ))

    # ════════════════════════════════════════════════════
    # PÁGINA: MÉDICO (ROL: Medico)
    # Sólo accesible después de que el admin organice.
    # → self._actor.ver_citas_asignadas()
    # ════════════════════════════════════════════════════

    def _build_medico(self) -> tk.Frame:
        frame = tk.Frame(self.contenido, bg=BG_APP)
        self._topbar(frame, "Vista del Médico",
                     "Citas asignadas en orden de prioridad", SAGE)

        bar = tk.Frame(frame, bg=BG_APP, padx=30, pady=10); bar.pack(fill="x")
        btn_primary(bar,"↻  Actualizar",self._refresh_medico,
                    SAGE,pady_=7,padx_=14).pack(side="left",padx=(0,8))
        btn_soft(bar,"📋  Ver Ficha",self._ver_ficha_medico,TERRA).pack(side="left")

        self._med_stats: dict[str,tk.Label] = {}
        for pk,lbl,fg_c,bg_c in [("p1","Adolescentes",P1_FG,P1_BG),
                                   ("p2","Adultos",P2_FG,P2_BG),
                                   ("p3","Niños/AM",P3_FG,P3_BG)]:
            pf = tk.Frame(bar,bg=bg_c,padx=12,pady=5); pf.pack(side="right",padx=4)
            n  = tk.Label(pf,text="0",font=("Georgia",13,"bold"),bg=bg_c,fg=fg_c); n.pack()
            tk.Label(pf,text=lbl,font=("Segoe UI",7),bg=bg_c,fg=fg_c).pack()
            self._med_stats[pk]=n

        cols = ("Turno","Código","Paciente","Edad","Prioridad",
                "Médico","Fecha","Hora","Sala","EPS")
        tf, self._tabla_medico = self._make_table(frame, cols, 18)
        for col, w in zip(cols,[45,65,160,65,165,130,90,65,80,85]):
            self._tabla_medico.heading(col,text=col)
            self._tabla_medico.column(col,width=w,anchor="center")
        tf.pack(fill="both",expand=True,padx=30,pady=(0,10))

        self._aviso_medico = tk.Frame(frame, bg=AMBER_SOFT, padx=16, pady=10)
        tk.Label(self._aviso_medico,
                 text="⚠  El administrador aún no ha organizado las citas.\n"
                      "   Comuníquese con el administrador.",
                 font=FT_BODY, bg=AMBER_SOFT, fg=AMBER, justify="left").pack(anchor="w")
        return frame

    def _refresh_medico(self):
        for item in self._tabla_medico.get_children(): self._tabla_medico.delete(item)
        self._aviso_medico.pack_forget()
        # ← Medico.ver_citas_asignadas() → verifica bandera _organizado
        citas = self._actor.ver_citas_asignadas()
        if not citas:
            self._aviso_medico.pack(fill="x", padx=30, pady=(0,8))
            for p in (1,2,3): self._med_stats[f"p{p}"].config(text="0")
            return
        conteo = {1:0,2:0,3:0}
        for i,c in enumerate(citas):
            p = c.get("prioridad",0)
            if p in conteo: conteo[p]+=1
            self._tabla_medico.insert("","end",tags=(f"p{p}",),values=(
                i+1, c.get("codigo","-"),
                f"{c['nombre']} {c['apellidos']}",
                f"{c['edad']} años",
                f"P{p}  {TABLA_PRIORIDADES.get(p,'?')}",
                c.get("medico")     or "Sin asignar",
                c.get("fecha_cita") or "—",
                c.get("hora")       or "—",
                c.get("sala")       or "—",
                c.get("eps","-"),
            ))
        for p in (1,2,3): self._med_stats[f"p{p}"].config(text=str(conteo[p]))

    def _ver_ficha_medico(self):
        sel = self._tabla_medico.selection()
        if not sel:
            messagebox.showwarning("Sin selección","Seleccione una cita."); return
        codigo = str(self._tabla_medico.item(sel[0])["values"][1])
        for cita in self._actor.ver_citas_asignadas():
            if cita.get("codigo") == codigo:
                self._ventana_ficha(cita); return

    # ════════════════════════════════════════════════════
    # PÁGINA: BUSCAR (ROL: Usuario)
    # El paciente consulta su cita por documento.
    # → self._actor.buscar_mi_cita()
    # ════════════════════════════════════════════════════

    def _build_buscar(self) -> tk.Frame:
        frame = tk.Frame(self.contenido, bg=BG_APP)
        self._topbar(frame, "Consultar mi Cita",
                     "Ingrese su número de documento para ver el estado de su cita")

        zona = tk.Frame(frame, bg=BG_APP, padx=30, pady=22); zona.pack(fill="x")
        tk.Label(zona, text="Número de documento",
                 font=FT_LABEL, bg=BG_APP, fg=TXT_SEC).pack(anchor="w", pady=(0,6))

        sr = tk.Frame(zona, bg=BG_APP); sr.pack(fill="x")
        self._buscar_entry = tk.Entry(sr, font=("Segoe UI",13),
                                      bg=BG_INPUT, fg=TXT_BODY,
                                      insertbackground=self._color,
                                      relief="solid", bd=1, highlightthickness=2,
                                      highlightbackground=BORDER, highlightcolor=self._color)
        self._buscar_entry.pack(side="left", fill="x", expand=True, ipady=10, padx=(0,12))
        self._buscar_entry.bind("<Return>", lambda e: self._accion_buscar())
        self._buscar_entry.bind("<FocusIn>",
            lambda e: self._buscar_entry.config(highlightbackground=self._color))
        self._buscar_entry.bind("<FocusOut>",
            lambda e: self._buscar_entry.config(highlightbackground=BORDER))
        btn_primary(sr,"Buscar →",self._accion_buscar,
                    self._color,pady_=11,padx_=24).pack(side="left")
        tk.Label(zona, text="Ingrese el número exacto de su documento.",
                 font=FT_TINY, bg=BG_APP, fg=TXT_MUTED).pack(anchor="w", pady=(6,0))

        self._resultado_zone = tk.Frame(frame, bg=BG_APP, padx=30)
        self._resultado_zone.pack(fill="both", expand=True)
        self._buscar_entry.focus()
        return frame

    def _accion_buscar(self):
        for w in self._resultado_zone.winfo_children(): w.destroy()
        num_doc = self._buscar_entry.get().strip()
        if not num_doc:
            tk.Label(self._resultado_zone,
                     text="⚠  Ingrese un número de documento.",
                     font=FT_BODY, bg=BG_APP, fg=AMBER).pack(anchor="w", pady=10); return

        # ← Usuario.buscar_mi_cita() → buscar_por_documento() → recorrido del zip
        cita = self._actor.buscar_mi_cita(num_doc)
        if not cita:
            tk.Label(self._resultado_zone,
                     text=f"No se encontró cita con el documento: {num_doc}",
                     font=FT_BODY, bg=BG_APP, fg=BRICK).pack(anchor="w", pady=10); return

        p = cita.get("prioridad",0)
        fg_p = P_FG.get(p,TERRA); bg_p = P_BG.get(p,TERRA_SOFT)

        tk.Label(self._resultado_zone, text="Cita encontrada",
                 font=("Segoe UI Semibold",11),
                 bg=BG_APP, fg=SAGE).pack(anchor="w", pady=(10,8))

        card_f = tk.Frame(self._resultado_zone, bg=BG_CARD, relief="flat", bd=0)
        card_f.pack(fill="x")
        tk.Frame(card_f, bg=fg_p, width=5).pack(side="left", fill="y")
        content = tk.Frame(card_f, bg=BG_CARD, padx=22, pady=18)
        content.pack(side="left", fill="both", expand=True)

        head = tk.Frame(content, bg=BG_CARD); head.pack(fill="x", pady=(0,6))
        tk.Label(head, text=f"{cita['nombre']} {cita['apellidos']}",
                 font=("Georgia",14,"bold"), bg=BG_CARD, fg=TXT_H).pack(side="left")
        tk.Label(content, text=f"Código: {cita.get('codigo','?')}",
                 font=FT_TINY, bg=BG_CARD, fg=TXT_MUTED).pack(anchor="w", pady=(0,12))

        grilla = tk.Frame(content, bg=BG_CARD); grilla.pack(fill="x")
        grilla.columnconfigure((0,1), weight=1)
        # Usuario ve sus datos básicos + estado de asignación (SIN estadísticas ni prioridades)
        for i,(lbl,val) in enumerate([
            ("Documento", f"{cita.get('tipo_documento','-')}: {cita.get('numero_documento','-')}"),
            ("Edad",      f"{cita.get('edad','-')} años"),
            ("EPS",       cita.get("eps","-")),
            ("Teléfono",  cita.get("telefono","-")),
            ("Médico",    cita.get("medico") or "Pendiente de asignación"),
            ("Fecha cita",cita.get("fecha_cita") or "Pendiente"),
            ("Hora",      cita.get("hora") or "Pendiente"),
            ("Sala",      cita.get("sala") or "Pendiente"),
        ]):
            r,c_ = divmod(i,2)
            cell = tk.Frame(grilla,bg=BG_CARD2,padx=12,pady=8)
            cell.grid(row=r,column=c_,padx=4,pady=3,sticky="ew")
            tk.Label(cell,text=lbl,font=("Segoe UI Semibold",8),
                     bg=BG_CARD2,fg=TXT_MUTED).pack(anchor="w")
            tk.Label(cell,text=val,font=FT_BODY,
                     bg=BG_CARD2,fg=TXT_BODY).pack(anchor="w")
