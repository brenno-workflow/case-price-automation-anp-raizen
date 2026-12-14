
import sys
from pathlib import Path

# ==========================================
# IMPORT PATH
# ==========================================

SRC_DIR = Path(__file__).resolve().parent.parent

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


# ==========================================
# LIBS
# ==========================================

import tkinter as tk
from tkinter import ttk, messagebox

from dashboard.config import (
    WINDOW_TITLE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    COLORS,
    DEFAULT_PRODUCT,
    RANKING_LIMIT
)

from dashboard.data_access import (
    get_dashboard_data,
    get_filter_options
)

from dashboard.components import (
    create_kpi_card,
    create_ranking_table,
    configure_styles
)

from dashboard.filters import create_filters

from dashboard.charts import (
    create_charts,
    update_charts
)

from dashboard.updater_ui import configure_update_button

from dashboard.rankings import populate_ranking

from dashboard.indicators.window import open_indicators_window

from services.analytics import get_municipality_ranking


# ==========================================
# FORMATTERS
# ==========================================

def format_number(value):
    try:
        return f"{int(value):,}".replace(",", ".")
    except (ValueError, TypeError):
        return "0"


def format_date(value):
    if not value:
        return "-"

    return str(value)


# ==========================================
# DASHBOARD
# ==========================================

def create_dashboard():

    # ==========================================
    # ROOT
    # ==========================================

    root = tk.Tk()

    root.title(WINDOW_TITLE)
    root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
    root.minsize(1100, 750)
    root.configure(bg=COLORS["background"])

    configure_styles()

    # ==========================================
    # MAIN CONTAINER
    # ==========================================

    main_frame = tk.Frame(
        root,
        bg=COLORS["background"],
        padx=22,
        pady=18
    )

    main_frame.pack(
        fill="both",
        expand=True
    )

    # ==========================================
    # HEADER
    # ==========================================

    header = tk.Frame(
        main_frame,
        bg=COLORS["background"]
    )

    header.pack(
        fill="x",
        pady=(0, 18)
    )

    title_label = tk.Label(
        header,
        text="Monitoramento de Combustíveis",
        bg=COLORS["background"],
        fg=COLORS["text"],
        font=("Arial", 20, "bold")
    )

    title_label.pack(side="left")

    # ==========================================
    # INITIAL DATA
    # ==========================================

    try:
        dashboard_data = get_dashboard_data()
        products, states = get_filter_options()

    except Exception as error:
        messagebox.showerror(
            "Erro ao carregar dados",
            f"Não foi possível carregar os dados iniciais:\n{error}"
        )
        root.destroy()
        return

    # ==========================================
    # KPI CARDS
    # ==========================================

    kpi_container = tk.Frame(
        main_frame,
        bg=COLORS["background"]
    )

    kpi_container.pack(
        fill="x",
        pady=(0, 15)
    )

    for column in range(4):
        kpi_container.columnconfigure(column, weight=1)

    kpi_cards = {}

    kpi_definitions = [
        (
            "registros",
            "Registros",
            format_number(
                dashboard_data.get("total_registros", 0)
            )
        ),
        (
            "postos",
            "Postos",
            format_number(
                dashboard_data.get("total_postos", 0)
            )
        ),
        (
            "estados",
            "Estados",
            format_number(
                dashboard_data.get("total_estados", 0)
            )
        ),
        (
            "periodo",
            "Período analisado",
            (
                f"{format_date(dashboard_data.get('primeira_coleta'))}"
                f" até "
                f"{format_date(dashboard_data.get('ultima_coleta'))}"
            )
        )
    ]

    for index, (key, title, value) in enumerate(kpi_definitions):

        card, value_label = create_kpi_card(
            kpi_container,
            title,
            value
        )

        card.grid(
            row=0,
            column=index,
            sticky="nsew",
            padx=5
        )

        kpi_cards[key] = value_label

    # ==========================================
    # FILTERS
    # ==========================================

    filters_frame = tk.LabelFrame(
        main_frame,
        text="Filtros",
        bg=COLORS["card"],
        fg=COLORS["text"],
        font=("Arial", 10, "bold"),
        padx=12,
        pady=10,
        relief="solid",
        bd=1
    )

    filters_frame.pack(
        fill="x",
        pady=(0, 15)
    )

    # ==========================================
    # CHARTS
    # ==========================================

    charts_frame = tk.Frame(
        main_frame,
        bg=COLORS["background"],
        height=350
    )

    charts_frame.pack(
        fill="both",
        expand=True,
        pady=(0, 12)
    )

    charts_frame.pack_propagate(False)

    charts = create_charts(charts_frame)

    # ==========================================
    # RANKINGS
    # ==========================================

    rankings_frame = tk.Frame(
        main_frame,
        bg=COLORS["background"],
        height=220
    )

    rankings_frame.pack(
        fill="x",
        pady=(0, 5)
    )

    rankings_frame.pack_propagate(False)

    rankings_frame.columnconfigure(0, weight=1)
    rankings_frame.columnconfigure(1, weight=1)

    ranking_top_frame, ranking_top_tree = create_ranking_table(
        rankings_frame,
        "Municípios onde a Raízen está mais cara"
    )

    ranking_bottom_frame, ranking_bottom_tree = create_ranking_table(
        rankings_frame,
        "Municípios onde a Raízen está mais barata"
    )

    ranking_top_frame.grid(
        row=0,
        column=0,
        sticky="nsew",
        padx=(0, 6)
    )

    ranking_bottom_frame.grid(
        row=0,
        column=1,
        sticky="nsew",
        padx=(6, 0)
    )

    # ==========================================
    # RANKING REFRESH
    # ==========================================

    def refresh_rankings(product, state):

        if not product or product == "Todos":
            populate_ranking(ranking_top_tree, [])
            populate_ranking(ranking_bottom_tree, [])
            return

        try:
            state_filter = (
                state
                if state and state != "Todos"
                else None
            )

            ranking_data = get_municipality_ranking(
                product=product,
                state=state_filter,
                limit=RANKING_LIMIT
            )

            top_rows = ranking_data.get("mais_caros", [])
            bottom_rows = ranking_data.get("mais_baratos", [])

            populate_ranking(
                ranking_top_tree,
                top_rows
            )

            populate_ranking(
                ranking_bottom_tree,
                bottom_rows
            )

        except Exception as error:
            messagebox.showerror(
                "Erro nos rankings",
                f"Não foi possível atualizar os rankings:\n{error}"
            )

    # ==========================================
    # DASHBOARD REFRESH
    # ==========================================

    def refresh_dashboard():

        product = product_var.get()
        state = state_var.get()

        try:
            update_charts(
                charts,
                product,
                state
            )

            refresh_rankings(
                product,
                state
            )

        except Exception as error:
            messagebox.showerror(
                "Erro ao atualizar dashboard",
                str(error)
            )

    # ==========================================
    # FILTER CALLBACK
    # ==========================================

    product_var, state_var = create_filters(
        filters_frame,
        products,
        states,
        lambda product, state: (
            update_charts(charts, product, state),
            refresh_rankings(product, state)
        )
    )

    # ==========================================
    # INDICATORS BUTTON
    # ==========================================

    def show_indicators():

        open_indicators_window(
            root,
            product=product_var.get(),
            state=(
                state_var.get()
                if state_var.get() != "Todos"
                else None
            )
        )

    indicators_button = ttk.Button(
        header,
        text="Indicadores completos",
        command=show_indicators
    )

    indicators_button.pack(side="right", padx=(10, 0))

    # ==========================================
    # INITIAL FILTER
    # ==========================================

    if DEFAULT_PRODUCT in products:
        product_var.set(DEFAULT_PRODUCT)

    elif products:
        product_var.set(products[0])

    # ==========================================
    # INITIAL REFRESH
    # ==========================================

    refresh_dashboard()

    # ==========================================
    # UPDATE COMPLETION
    # ==========================================

    def on_update_complete():

        try:
            updated_data = get_dashboard_data()

            kpi_cards["registros"].config(
                text=format_number(
                    updated_data.get("total_registros", 0)
                )
            )

            kpi_cards["postos"].config(
                text=format_number(
                    updated_data.get("total_postos", 0)
                )
            )

            kpi_cards["estados"].config(
                text=format_number(
                    updated_data.get("total_estados", 0)
                )
            )

            kpi_cards["periodo"].config(
                text=(
                    f"{format_date(updated_data.get('primeira_coleta'))}"
                    f" até "
                    f"{format_date(updated_data.get('ultima_coleta'))}"
                )
            )

            refresh_dashboard()

        except Exception as error:
            messagebox.showerror(
                "Erro na atualização",
                f"Não foi possível atualizar o dashboard:\n{error}"
            )

    # ==========================================
    # UPDATE BUTTON
    # ==========================================

    configure_update_button(
        header,
        root,
        on_update_complete
    )

    # ==========================================
    # START
    # ==========================================

    root.mainloop()


# ==========================================
# ENTRY POINT
# ==========================================

def main():
    create_dashboard()


if __name__ == "__main__":
    main()
