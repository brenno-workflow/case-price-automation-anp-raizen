
import tkinter as tk
from tkinter import ttk

from dashboard.config import COLORS

def create_filters(parent, products, states, on_change):

    container = tk.Frame(
        parent,
        bg=COLORS["background"],
        pady=10
    )

    container.pack(fill="x", pady=15)

    # ==========================================
    # ESTILOS DOS FILTROS
    # ==========================================

    style = ttk.Style()

    style.configure(
        "Custom.TCombobox",
        fieldbackground=COLORS["card"],
        background=COLORS["card"],
        foreground=COLORS["text"],
        arrowcolor=COLORS["text"],
        padding=8,
        font=("Arial", 10)
    )

    style.map(
        "Custom.TCombobox",
        fieldbackground=[
            ("readonly", COLORS["card"])
        ],
        foreground=[
            ("readonly", COLORS["text"])
        ],
        selectbackground=[
            ("readonly", COLORS["card"])
        ],
        selectforeground=[
            ("readonly", COLORS["text"])
        ]
    )

    # ==========================================
    # FILTRO DE COMBUSTÍVEL
    # ==========================================

    product_frame = tk.Frame(
        container,
        bg=COLORS["background"]
    )

    product_frame.pack(
        side="left",
        padx=(0, 30)
    )

    tk.Label(
        product_frame,
        text="COMBUSTÍVEL",
        bg=COLORS["background"],
        fg=COLORS["text"],
        font=("Arial", 10, "bold")
    ).pack(anchor="w", pady=(0, 8))

    product_var = tk.StringVar(value="Todos")

    product_combo = ttk.Combobox(
        product_frame,
        textvariable=product_var,
        values=["Todos"] + products,
        state="readonly",
        width=35,
        style="Custom.TCombobox",
        font=("Arial", 11)
    )

    product_combo.pack(ipady=5)

    # ==========================================
    # FILTRO DE ESTADO
    # ==========================================

    state_frame = tk.Frame(
        container,
        bg=COLORS["background"]
    )

    state_frame.pack(side="left")

    tk.Label(
        state_frame,
        text="ESTADO",
        bg=COLORS["background"],
        fg=COLORS["text"],
        font=("Arial", 10, "bold")
    ).pack(anchor="w", pady=(0, 8))

    state_var = tk.StringVar(value="Todos")

    state_combo = ttk.Combobox(
        state_frame,
        textvariable=state_var,
        values=["Todos"] + states,
        state="readonly",
        width=20,
        style="Custom.TCombobox",
        font=("Arial", 11)
    )

    state_combo.pack(ipady=5)

    # ==========================================
    # EVENTOS
    # ==========================================

    def apply_filters(event=None):

        on_change(
            product_var.get(),
            state_var.get()
        )

    product_combo.bind(
        "<<ComboboxSelected>>",
        apply_filters
    )

    state_combo.bind(
        "<<ComboboxSelected>>",
        apply_filters
    )

    return product_var, state_var
