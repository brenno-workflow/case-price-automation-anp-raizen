import tkinter as tk
from tkinter import ttk

from database.connection import get_connection


def get_price_variation(product, period="weekly", state=None):
    if period == "weekly":
        period_format = "%Y-%W"
    elif period == "monthly":
        period_format = "%Y-%m"
    else:
        raise ValueError("Período inválido.")

    query = f"""
        SELECT
            strftime('{period_format}', data_coleta) AS periodo,
            AVG(preco_revenda) AS preco_medio
        FROM precos_combustiveis
        WHERE produto = ?
          AND preco_revenda IS NOT NULL
    """

    params = [product]

    if state:
        query += " AND estado = ?"
        params.append(state)

    query += """
        GROUP BY periodo
        ORDER BY periodo DESC
        LIMIT 12
    """

    with get_connection() as connection:
        rows = connection.execute(query, params).fetchall()

    rows.reverse()

    result = []

    for index, row in enumerate(rows):
        periodo, preco_medio = row

        variacao = None

        if index > 0:
            preco_anterior = rows[index - 1][1]

            if preco_anterior:
                variacao = (
                    (preco_medio - preco_anterior)
                    / preco_anterior
                ) * 100

        result.append({
            "periodo": periodo,
            "preco_medio": preco_medio,
            "variacao": variacao
        })

    return result


def create_variation_table(parent, title, product, period, state=None):
    frame = ttk.LabelFrame(parent, text=title, padding=10)

    columns = ("periodo", "preco", "variacao")

    tree = ttk.Treeview(
        frame,
        columns=columns,
        show="headings",
        height=12
    )

    tree.heading("periodo", text="Período")
    tree.heading("preco", text="Preço médio")
    tree.heading("variacao", text="Variação (%)")

    tree.column("periodo", width=150, anchor="center")
    tree.column("preco", width=150, anchor="center")
    tree.column("variacao", width=150, anchor="center")

    try:
        rows = get_price_variation(
            product=product,
            period=period,
            state=state
        )

        for row in rows:
            variation = row["variacao"]

            tree.insert(
                "",
                "end",
                values=(
                    row["periodo"],
                    f"R$ {row['preco_medio']:.3f}",
                    f"{variation:+.2f}%" if variation is not None else "-"
                )
            )

    except Exception as error:
        tree.insert("", "end", values=(f"Erro: {error}", "", ""))

    tree.pack(fill="both", expand=True)
    return frame