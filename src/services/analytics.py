
# ==========================================
# LIBS
# ==========================================

import sys
from pathlib import Path

# ==========================================
# PATH
# ==========================================

SRC_DIR = Path(__file__).resolve().parents[1]

if str(SRC_DIR) not in sys.path:
    sys.path.append(str(SRC_DIR))

from database.connection import get_connection


# ==========================================
# CONSTANTS
# ==========================================

# Proxy para a rede Shell. Correspondência a validar.
RAIZEN_BRANDS = ("RAIZEN", "RAIZEN MIME")

DEFAULT_PERIOD_DAYS = 30
MIN_RAIZEN_STATIONS = 5
MIN_COMPETITOR_STATIONS = 10

DIMENSIONS = {
    "produto": "produto",
    "bandeira": "bandeira",
    "estado": "estado",
    "municipio": "municipio",
}


# ==========================================
# HELPERS
# ==========================================

def _fetch_all(sql, params=()):
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(sql, params)
        return [dict(row) for row in cursor.fetchall()]


def _fetch_one(sql, params=()):
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(sql, params)
        row = cursor.fetchone()
        return dict(row) if row else None


# ==========================================
# AVERAGE PRICE BY DIMENSION
# ==========================================

def get_average_prices(dimension, product=None, state=None, brand=None):
    """
    Retorna preço médio agrupado por produto, bandeira,
    estado ou município.
    """

    if dimension not in DIMENSIONS:
        raise ValueError(
            "Dimensão inválida. Use produto, bandeira, estado ou municipio."
        )

    column = DIMENSIONS[dimension]

    conditions = [
        f"{column} IS NOT NULL",
        f"TRIM({column}) <> ''",
        "preco_revenda > 0",
    ]

    params = []

    if product:
        conditions.append("produto = ?")
        params.append(product)

    if state:
        conditions.append("estado = ?")
        params.append(state)

    if brand:
        conditions.append("bandeira = ?")
        params.append(brand)

    where = " AND ".join(conditions)

    sql = f"""
        SELECT
            {column} AS categoria,
            ROUND(AVG(preco_revenda), 3) AS preco_medio,
            COUNT(*) AS quantidade_registros,
            COUNT(DISTINCT cnpj) AS quantidade_postos
        FROM precos_combustiveis
        WHERE {where}
        GROUP BY {column}
        ORDER BY preco_medio DESC
    """

    return _fetch_all(sql, params)


def get_average_by_product(state=None, brand=None):
    return get_average_prices(
        "produto", state=state, brand=brand
    )


def get_average_by_brand(product=None, state=None):
    return get_average_prices(
        "bandeira", product=product, state=state
    )


def get_average_by_state(product=None, brand=None):
    return get_average_prices(
        "estado", product=product, brand=brand
    )


def get_average_by_municipality(product=None, state=None, brand=None):
    return get_average_prices(
        "municipio",
        product=product,
        state=state,
        brand=brand
    )


# ==========================================
# WEEKLY AND MONTHLY PRICE VARIATION
# ==========================================

def get_price_variation(product, period="weekly", state=None):
    """
    Compara a média do período atual com a do período anterior.

    weekly: últimos 7 dias disponíveis contra os 7 anteriores.
    monthly: últimos 30 dias disponíveis contra os 30 anteriores.
    """

    if period not in ("weekly", "monthly"):
        raise ValueError("Use period='weekly' ou period='monthly'.")

    days = 7 if period == "weekly" else 30

    sql = """
        WITH latest_date AS (
            SELECT MAX(date(data_coleta)) AS max_date
            FROM precos_combustiveis
            WHERE produto = ?
        ),

        prices AS (
            SELECT
                AVG(
                    CASE
                        WHEN date(p.data_coleta) >
                            date(ld.max_date, ?)
                        THEN p.preco_revenda
                    END
                ) AS preco_atual,

                AVG(
                    CASE
                        WHEN date(p.data_coleta) <=
                            date(ld.max_date, ?)
                        AND date(p.data_coleta) >
                            date(ld.max_date, ?)
                        THEN p.preco_revenda
                    END
                ) AS preco_anterior,

                MAX(ld.max_date) AS data_referencia

            FROM precos_combustiveis p
            CROSS JOIN latest_date ld

            WHERE p.produto = ?
            AND p.preco_revenda > 0
            AND date(p.data_coleta) >
                date(ld.max_date, ?)

            AND (? IS NULL OR p.estado = ?)
        )

        SELECT
            preco_atual,
            preco_anterior,
            data_referencia
        FROM prices
    """

    current_modifier = f"-{days} days"
    previous_modifier = f"-{days * 2} days"

    row = _fetch_one(
        sql,
        (
            product,
            current_modifier,
            current_modifier,
            previous_modifier,
            product,
            previous_modifier,
            state,
            state,
        )
    )

    if not row or row["preco_atual"] is None:
        return None

    current = row["preco_atual"]
    previous = row["preco_anterior"]

    if previous is None or previous == 0:
        difference = None
        percentage = None
    else:
        difference = current - previous
        percentage = (difference / previous) * 100

    return {
        "periodo": period,
        "data_referencia": row["data_referencia"],
        "preco_atual": round(current, 3),
        "preco_anterior": (
            round(previous, 3) if previous is not None else None
        ),
        "diferenca": (
            round(difference, 3) if difference is not None else None
        ),
        "variacao_percentual": (
            round(percentage, 2) if percentage is not None else None
        ),
    }


def get_weekly_variation(product, state=None):
    return get_price_variation(product, "weekly", state)


def get_monthly_variation(product, state=None):
    return get_price_variation(product, "monthly", state)


# ==========================================
# SHELL / COMPETITOR COMPARISON
# ==========================================

def get_shell_comparison(
    product,
    state=None,
    days=DEFAULT_PERIOD_DAYS,
    min_raizen_stations=MIN_RAIZEN_STATIONS,
    min_competitor_stations=MIN_COMPETITOR_STATIONS
):
    """
    Compara RAIZEN + RAIZEN MIME com as demais bandeiras
    por município, considerando a média por posto no período.
    """

    sql = """
        WITH latest_date AS (
            SELECT MAX(date(data_coleta)) AS max_date
            FROM precos_combustiveis
            WHERE produto = ?
        ),

        station_prices AS (
            SELECT
                p.cnpj,
                p.estado,
                p.municipio,
                UPPER(TRIM(p.bandeira)) AS bandeira,
                AVG(p.preco_revenda) AS preco_medio_posto

            FROM precos_combustiveis p
            CROSS JOIN latest_date ld

            WHERE p.produto = ?
            AND date(p.data_coleta) >= date(ld.max_date, ?)
            AND date(p.data_coleta) <= ld.max_date
            AND p.preco_revenda > 0
            AND p.cnpj IS NOT NULL
            AND p.bandeira IS NOT NULL
            AND TRIM(p.bandeira) <> ''
            AND (? IS NULL OR p.estado = ?)

            GROUP BY
                p.cnpj,
                p.estado,
                p.municipio,
                UPPER(TRIM(p.bandeira))
        )

        SELECT
            estado,
            municipio,

            AVG(
                CASE
                    WHEN bandeira IN (?, ?)
                    THEN preco_medio_posto
                END
            ) AS preco_raizen,

            AVG(
                CASE
                    WHEN bandeira NOT IN (?, ?)
                    THEN preco_medio_posto
                END
            ) AS preco_concorrentes,

            COUNT(
                DISTINCT CASE
                    WHEN bandeira IN (?, ?)
                    THEN cnpj
                END
            ) AS postos_raizen,

            COUNT(
                DISTINCT CASE
                    WHEN bandeira NOT IN (?, ?)
                    THEN cnpj
                END
            ) AS postos_concorrentes

        FROM station_prices

        GROUP BY estado, municipio

        HAVING postos_raizen >= ?
        AND postos_concorrentes >= ?

        ORDER BY estado, municipio
    """

    params = [
        product,
        product,
        f"-{int(days)} days",
        state,
        state,
        *RAIZEN_BRANDS,
        *RAIZEN_BRANDS,
        *RAIZEN_BRANDS,
        *RAIZEN_BRANDS,
        int(min_raizen_stations),
        int(min_competitor_stations),
    ]

    rows = _fetch_all(sql, params)

    results = []

    for row in rows:
        raizen_price = row["preco_raizen"]
        competitor_price = row["preco_concorrentes"]

        if raizen_price is None or competitor_price is None:
            continue

        difference = raizen_price - competitor_price

        percentage = (
            difference / competitor_price * 100
            if competitor_price
            else 0
        )

        results.append({
            "estado": row["estado"],
            "municipio": row["municipio"],
            "preco_raizen": round(raizen_price, 3),
            "preco_concorrentes": round(competitor_price, 3),
            "diferenca": round(difference, 3),
            "diferenca_percentual": round(percentage, 2),
            "postos_raizen": row["postos_raizen"],
            "postos_concorrentes": row["postos_concorrentes"],
        })

    return results

# ==========================================
# MUNICIPALITY RANKING
# ==========================================

def get_municipality_ranking(
    product,
    state=None,
    limit=10,
    days=DEFAULT_PERIOD_DAYS
):
    """
    Retorna os municípios onde a referência Raízen
    está mais cara ou mais barata que concorrentes.

    Para o ranking, considera pelo menos:
    - 1 posto Raízen;
    - 1 posto concorrente.
    """

    results = get_shell_comparison(
        product=product,
        state=state,
        days=days,
        min_raizen_stations=1,
        min_competitor_stations=1
    )

    more_expensive = sorted(
        [
            item for item in results
            if item["diferenca"] > 0
        ],
        key=lambda item: item["diferenca_percentual"],
        reverse=True
    )[:limit]

    cheaper = sorted(
        [
            item for item in results
            if item["diferenca"] < 0
        ],
        key=lambda item: item["diferenca_percentual"]
    )[:limit]

    return {
        "mais_caros": more_expensive,
        "mais_baratos": cheaper,
    }

# ==========================================
# DISTRIBUTION MARGIN
# ==========================================

def get_estimated_margin(product, state=None):
    """
    A base atual contém preços de revenda.
    Não há coluna de preço de distribuição confirmada.
    Portanto, não calcula uma margem fictícia.
    """

    return {
        "disponivel": False,
        "mensagem": (
            "Não há dados de preço de distribuição "
            "integrados à base atual."
        ),
    }
