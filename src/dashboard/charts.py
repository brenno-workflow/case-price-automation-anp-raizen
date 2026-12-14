
import tkinter as tk

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from dashboard.config import COLORS
from dashboard.data_access import (
    get_weekly_prices,
    get_regional_prices
)


def create_charts(parent):

    container = tk.Frame(
        parent,
        bg=COLORS["background"],
        height=390
    )

    container.pack(fill="x", pady=10)
    container.pack_propagate(False)

    figure = Figure(
        figsize=(12, 3.8),
        dpi=100,
        facecolor=COLORS["background"]
    )

    ax_weekly = figure.add_subplot(121)
    ax_regional = figure.add_subplot(122)

    canvas = FigureCanvasTkAgg(
        figure,
        master=container
    )

    canvas.get_tk_widget().pack(
        fill="both",
        expand=True
    )

    return {
        "figure": figure,
        "ax_weekly": ax_weekly,
        "ax_regional": ax_regional,
        "canvas": canvas
    }


def update_charts(charts, product, state):

    ax_weekly = charts["ax_weekly"]
    ax_regional = charts["ax_regional"]
    canvas = charts["canvas"]

    for ax in (ax_weekly, ax_regional):

        ax.clear()
        ax.set_facecolor(COLORS["card"])
        ax.tick_params(colors=COLORS["secondary"])
        ax.title.set_color(COLORS["text"])

        for spine in ax.spines.values():
            spine.set_color(COLORS["grid"])

    if product == "Todos":

        ax_weekly.set_title("Selecione um combustível")
        ax_regional.set_title("Selecione um combustível")

        canvas.draw_idle()
        return

    # ==========================================
    # HISTÓRICO SEMANAL
    # ==========================================

    weekly_data = get_weekly_prices(
        product,
        state
    )

    if weekly_data:

        weeks = [
            row["semana"]
            for row in weekly_data
        ]

        prices = [
            row["preco_medio"]
            for row in weekly_data
        ]

        ax_weekly.plot(
            weeks,
            prices,
            color=COLORS["chart"],
            linewidth=2
        )

        ax_weekly.set_title(
            "Evolução semanal dos preços",
            fontsize=10,
            color=COLORS["text"]
        )

        ax_weekly.tick_params(
            axis="x",
            labelrotation=45,
            labelsize=7
        )

        ax_weekly.grid(
            alpha=0.2,
            color=COLORS["grid"]
        )

    else:

        ax_weekly.set_title("Sem dados históricos")

    # ==========================================
    # PREÇO MÉDIO POR LOCALIDADE
    # ==========================================

    regional_data = get_regional_prices(
        product,
        state
    )

    if regional_data:

        locations = [
            row["localidade"]
            for row in regional_data
        ]

        prices = [
            row["preco_medio"]
            for row in regional_data
        ]

        positions = list(range(len(locations)))

        ax_regional.barh(
            positions,
            prices,
            color=COLORS["competitor"],
            height=0.45
        )

        ax_regional.set_yticks(positions)
        ax_regional.set_yticklabels(
            locations,
            fontsize=8
        )

        ax_regional.invert_yaxis()

        # Espaço entre os nomes das localidades
        ax_regional.tick_params(
            axis="y",
            colors=COLORS["secondary"],
            pad=8,
            labelsize=8
        )

        ax_regional.set_title(
            "Preço médio por localidade",
            fontsize=10,
            color=COLORS["text"]
        )

        ax_regional.grid(
            axis="x",
            alpha=0.2,
            color=COLORS["grid"]
        )

    else:

        ax_regional.set_title("Sem dados regionais")

    charts["figure"].tight_layout(pad=2)

    canvas.draw_idle()
