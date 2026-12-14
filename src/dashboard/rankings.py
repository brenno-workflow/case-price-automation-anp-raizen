
def populate_ranking(tree, rows):

    tree.delete(*tree.get_children())

    if not rows:
        return

    for row in rows:

        if not isinstance(row, dict):
            continue

        municipio = row.get("municipio", "")
        estado = row.get("estado", "")

        preco_raizen = row.get("preco_raizen")
        preco_concorrentes = row.get("preco_concorrentes")
        diferenca = row.get("diferenca_percentual")

        def format_price(value):
            if value is None:
                return "-"
            return f"R$ {float(value):.3f}"

        def format_percentage(value):
            if value is None:
                return "-"
            return f"{float(value):+.2f}%"

        tree.insert(
            "",
            "end",
            values=(
                municipio,
                estado,
                format_price(preco_raizen),
                format_price(preco_concorrentes),
                format_percentage(diferenca)
            )
        )
