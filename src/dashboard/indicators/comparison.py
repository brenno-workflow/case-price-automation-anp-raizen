import tkinter as tk
from tkinter import ttk

from services.analytics import get_shell_comparison


def create_comparison_tab(parent, product, state=None):
    frame = ttk.Frame(parent, padding=10)

    ttk.Label(
        frame,
        text="Raízen (proxy para Shell) x concorrentes",
        font=("Arial", 12, "bold")
    ).pack(anchor="w", pady=(0, 10))

    ttk.Label(
        frame,
        text=(
            "A comparação utiliza os registros identificados como RAIZEN "
            "e RAIZEN MIME na base da ANP. A correspondência com a rede "
            "Shell deve ser validada."
        ),
        wraplength=950
    ).pack(anchor="w", pady=(0, 10))

    columns = (
        "municipio",
        "estado",
        "raizen",
        "concorrentes",
        "diferenca",
        "percentual",
        "postos_raizen",
        "postos_concorrentes"
    )

    tree = ttk.Treeview(
        frame,
        columns=columns,
        show="headings",
        height=20
    )

    headings = {
        "municipio": "Município",
        "estado": "UF",
        "raizen": "Raízen",
        "concorrentes": "Concorrentes",
        "diferenca": "Diferença (R$)",
        "percentual": "Diferença (%)",
        "postos_raizen": "Postos Raízen",
        "postos_concorrentes": "Postos concorrentes"
    }

    widths = {
        "municipio": 160,
        "estado": 50,
        "raizen": 100,
        "concorrentes": 120,
        "diferenca": 110,
        "percentual": 110,
        "postos_raizen": 110,
        "postos_concorrentes": 150
    }

    for column in columns:
        tree.heading(column, text=headings[column])
        tree.column(column, width=widths[column], anchor="center")

    try:
        rows = get_shell_comparison(
            product=product,
            state=state
        )

        for row in rows:
            tree.insert(
                "",
                "end",
                values=(
                    row.get("municipio", ""),
                    row.get("estado", ""),
                    f"R$ {row.get('preco_raizen', 0):.3f}",
                    f"R$ {row.get('preco_concorrentes', 0):.3f}",
                    f"R$ {row.get('diferenca', 0):.3f}",
                    f"{row.get('diferenca_percentual', 0):.2f}%",
                    row.get("postos_raizen", 0),
                    row.get("postos_concorrentes", 0)
                )
            )

    except Exception as error:
        ttk.Label(
            frame,
            text=f"Não foi possível carregar a comparação: {error}"
        ).pack(anchor="w")

    tree.pack(fill="both", expand=True)
    return frame