from database.connection import get_connection

def get_dashboard_data():
    """Retorna os indicadores gerais do banco de dados."""

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_registros,
                COUNT(DISTINCT cnpj) AS total_postos,
                COUNT(DISTINCT estado) AS total_estados,
                MIN(data_coleta) AS primeira_coleta,
                MAX(data_coleta) AS ultima_coleta
            FROM precos_combustiveis
        """)

        result = cursor.fetchone()

        return dict(result) if result else {}

    finally:
        conn.close()

def get_filter_options():
    """Retorna os combustíveis e estados disponíveis."""

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT DISTINCT produto
            FROM precos_combustiveis
            WHERE produto IS NOT NULL
            ORDER BY produto
        """)

        products = [row["produto"] for row in cursor.fetchall()]

        cursor.execute("""
            SELECT DISTINCT estado
            FROM precos_combustiveis
            WHERE estado IS NOT NULL
            ORDER BY estado
        """)

        states = [row["estado"] for row in cursor.fetchall()]

        return products, states

    finally:
        conn.close()

def get_weekly_prices(product, state=None):
    """Retorna a média semanal de preços."""

    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            SELECT
                strftime('%Y-%W', data_coleta) AS semana,
                AVG(preco_revenda) AS preco_medio
            FROM precos_combustiveis
            WHERE produto = ?
        """

        params = [product]

        if state and state != "Todos":
            query += " AND estado = ?"
            params.append(state)

        query += """
            GROUP BY semana
            ORDER BY semana
        """

        cursor.execute(query, params)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        conn.close()

def get_regional_prices(product, state=None):
    """Retorna a média de preços por estado ou município."""

    conn = get_connection()

    try:
        cursor = conn.cursor()

        if state and state != "Todos":

            query = """
                SELECT
                    municipio AS localidade,
                    AVG(preco_revenda) AS preco_medio
                FROM precos_combustiveis
                WHERE produto = ?
                  AND estado = ?
                GROUP BY municipio
                ORDER BY preco_medio DESC
                LIMIT 15
            """

            params = [product, state]

        else:

            query = """
                SELECT
                    estado AS localidade,
                    AVG(preco_revenda) AS preco_medio
                FROM precos_combustiveis
                WHERE produto = ?
                GROUP BY estado
                ORDER BY preco_medio DESC
            """

            params = [product]

        cursor.execute(query, params)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        conn.close()
