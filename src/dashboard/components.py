
import tkinter as tk
from tkinter import ttk

from dashboard.config import COLORS


def create_sidebar(root):
    # Mantida por compatibilidade, mas não será utilizada.
    return None


def create_kpi_card(parent, title, value):

    card = tk.Frame(
        parent,
        bg=COLORS["card"],
        padx=20,
        pady=16,
        highlightbackground=COLORS["border"],
        highlightthickness=1
    )

    tk.Label(
        card,
        text=title,
        bg=COLORS["card"],
        fg=COLORS["secondary"],
        font=("Arial", 10)
    ).pack(anchor="w")

    value_label = tk.Label(
        card,
        text=value,
        bg=COLORS["card"],
        fg=COLORS["text"],
        font=("Arial", 19, "bold")
    )

    value_label.pack(anchor="w", pady=(8, 0))

    return card, value_label


def create_ranking_table(parent, title):

    container = tk.Frame(
        parent,
        bg=COLORS["card"],
        padx=12,
        pady=12,
        highlightbackground=COLORS["border"],
        highlightthickness=1
    )

    tk.Label(
        container,
        text=title,
        bg=COLORS["card"],
        fg=COLORS["text"],
        font=("Arial", 10, "bold")
    ).pack(anchor="w", pady=(0, 10))

    table_frame = tk.Frame(container, bg=COLORS["card"])
    table_frame.pack(fill="both", expand=True)

    columns = (
        "municipio",
        "estado",
        "raizen",
        "concorrentes",
        "diferenca"
    )

    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        height=5
    )

    headings = {
        "municipio": "Município",
        "estado": "UF",
        "raizen": "Raízen",
        "concorrentes": "Concorrentes",
        "diferenca": "Diferença (%)"
    }

    for column, heading in headings.items():
        tree.heading(column, text=heading)

    tree.column("municipio", width=190, minwidth=130, anchor="w", stretch=True)
    tree.column("estado", width=55, minwidth=45, anchor="center", stretch=False)
    tree.column("raizen", width=110, minwidth=90, anchor="center", stretch=True)
    tree.column("concorrentes", width=130, minwidth=100, anchor="center", stretch=True)
    tree.column("diferenca", width=110, minwidth=90, anchor="center", stretch=True)

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(yscrollcommand=scrollbar.set)

    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    return container, tree


def configure_styles():

    style = ttk.Style()
    style.theme_use("clam")

    style.configure(
        ".",
        font=("Arial", 10),
        background=COLORS["background"],
        foreground=COLORS["text"]
    )

    style.configure(
        "TFrame",
        background=COLORS["background"]
    )

    style.configure(
        "TLabel",
        background=COLORS["background"],
        foreground=COLORS["text"]
    )

    style.configure(
        "TLabelFrame",
        background=COLORS["card"],
        foreground=COLORS["text"],
        bordercolor=COLORS["border"]
    )

    style.configure(
        "TLabelFrame.Label",
        background=COLORS["card"],
        foreground=COLORS["text"],
        font=("Arial", 10, "bold")
    )

    style.configure(
        "Treeview",
        background=COLORS["card"],
        foreground=COLORS["text"],
        fieldbackground=COLORS["card"],
        rowheight=31,
        borderwidth=0
    )

    style.configure(
        "Treeview.Heading",
        background="#EDF1EE",
        foreground=COLORS["text"],
        font=("Arial", 9, "bold"),
        relief="flat"
    )

    style.map(
        "Treeview",
        background=[("selected", COLORS["primary"])],
        foreground=[("selected", "#FFFFFF")]
    )

    style.configure(
        "TCombobox",
        fieldbackground=COLORS["card"],
        background=COLORS["card"],
        foreground=COLORS["text"]
    )

    style.configure(
        "TButton",
        background=COLORS["card"],
        foreground=COLORS["text"],
        bordercolor=COLORS["border"],
        padding=(12, 7)
    )

    style.map(
        "TButton",
        background=[("active", COLORS["card_hover"])],
        foreground=[("active", COLORS["primary"])]
    )
