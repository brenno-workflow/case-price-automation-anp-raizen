import tkinter as tk
from tkinter import ttk


def create_margin_tab(parent):
    frame = ttk.Frame(parent, padding=20)

    ttk.Label(
        frame,
        text="Margem estimada",
        font=("Arial", 14, "bold")
    ).pack(anchor="w", pady=(0, 15))

    ttk.Label(
        frame,
        text=(
            "Indicador indisponível na versão atual.\n\n"
            "A base integrada contém os preços de revenda coletados "
            "pela ANP, mas ainda não possui os preços de distribuição "
            "necessários para calcular a margem estimada.\n\n"
            "Cálculo previsto:\n"
            "Margem estimada = Preço de revenda - Preço de distribuição"
        ),
        justify="left",
        wraplength=800
    ).pack(anchor="w")

    return frame