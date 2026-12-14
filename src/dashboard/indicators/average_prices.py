import tkinter as tk
from tkinter import ttk

from database.connection import get_connection


def get_average_prices(dimension, product=None, state=None):
    allowed_dimensions = {
        "produto": "produto",
        "bandeira": "bandeira",
        "estado": "estado",
        "municipio": "municipio"
    }

    if dimension not in allowed_dimensions:
        raise ValueError("Dimensão inválida.")

    column = allowed_dimensions[dimension]

    query = f"""
        SELECT
            {column} AS categoria,
            AVG(preco_revenda) AS preco_medio,
            COUNT(*) AS registros,
            COUNT(DISTINCT cnpj) AS postos
        FROM precos_combustiveis
        WHERE preco_revenda IS NOT NULL
    """

    params = []

    if product:
        query += " AND produto = ?"
        params.append(product)

    if state:
        query += " AND estado = ?"
        params.append(state)

    query += f"""
        GROUP BY {column}
        ORDER BY preco_medio DESC
    """

    with get_connection() as connection:
        return connection.execute(query, params).fetchall()


def create_average_table(parent, title, dimension, product=None, state=None):
    frame = ttk.LabelFrame(parent, text=title, padding=10)

    columns = ("categoria", "preco", "postos", "registros")

    tree = ttk.Treeview(
        frame,
        columns=columns,
        show="headings",
        height=12
    )

    headings = {
        "categoria": "Categoria",
        "preco": "Preço médio",
        "postos": "Postos",
        "registros": "Registros"
    }

    for column in columns:
        tree.heading(column, text=headings[column])
        tree.column(column, width=150, anchor="center")

    try:
        rows = get_average_prices(
            dimension,
            product=product,
            state=state
        )

        for row in rows:
            categoria, preco, registros, postos = row

            tree.insert(
                "",
                "end",
                values=(
                    categoria,
                    f"R$ {preco:.3f}" if preco is not None else "-",
                    postos,
                    registros
                )
            )

    except Exception as error:
        tree.insert("", "end", values=(f"Erro: {error}", "", "", ""))

    tree.pack(fill="both", expand=True)
    return frame