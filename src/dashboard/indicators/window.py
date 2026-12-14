import tkinter as tk
from tkinter import ttk

from dashboard.indicators.average_prices import create_average_table
from dashboard.indicators.comparison import create_comparison_tab
from dashboard.indicators.variations import create_variation_table
from dashboard.indicators.margin import create_margin_tab


def open_indicators_window(root, product, state=None):
    window = tk.Toplevel(root)
    window.title("Indicadores de mercado")
    window.geometry("1200x750")
    window.minsize(900, 600)

    notebook = ttk.Notebook(window)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    # PREÇOS MÉDIOS
    average_tab = ttk.Frame(notebook, padding=10)
    notebook.add(average_tab, text="Preços médios")

    average_tab.columnconfigure(0, weight=1)
    average_tab.columnconfigure(1, weight=1)
    average_tab.rowconfigure(0, weight=1)
    average_tab.rowconfigure(1, weight=1)

    dimensions = [
        ("Por produto", "produto"),
        ("Por bandeira", "bandeira"),
        ("Por estado", "estado"),
        ("Por município", "municipio")
    ]

    for index, (title, dimension) in enumerate(dimensions):
        table = create_average_table(
            average_tab,
            title,
            dimension,
            product=product if dimension != "produto" else None,
            state=state
        )

        table.grid(
            row=index // 2,
            column=index % 2,
            sticky="nsew",
            padx=5,
            pady=5
        )

    # COMPARAÇÃO
    comparison_tab = create_comparison_tab(
        notebook,
        product,
        state
    )
    notebook.add(comparison_tab, text="Raízen x concorrentes")

    # VARIAÇÕES
    variation_tab = ttk.Frame(notebook, padding=10)
    notebook.add(variation_tab, text="Variação de preços")

    weekly = create_variation_table(
        variation_tab,
        "Variação semanal",
        product,
        "weekly",
        state
    )
    weekly.pack(fill="both", expand=True, pady=5)

    monthly = create_variation_table(
        variation_tab,
        "Variação mensal",
        product,
        "monthly",
        state
    )
    monthly.pack(fill="both", expand=True, pady=5)

    # MARGEM
    margin_tab = create_margin_tab(notebook)
    notebook.add(margin_tab, text="Margem estimada")

    return window