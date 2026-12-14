# ==========================================
# LIBS
# ==========================================

import sys

from pathlib import Path

# ==========================================
# GLOBAL
# ==========================================

# Identifica o diretório src
SRC_DIR = Path(__file__).resolve().parents[1]

# Adiciona src ao caminho de importação
sys.path.append(str(SRC_DIR))

# Importa a conexão com o banco
from database.connection import get_connection

# Nome da tabela principal
TABLE_NAME = "precos_combustiveis"

# ==========================================
# FUNCTIONS
# ==========================================

# Create
def create_tables():
    """
    Cria as tabelas do banco.
    """

    # TryCath
    try:

        # Abre conexão com o banco
        with get_connection() as __connection:

            __cursor = __connection.cursor()

            # Cria a tabela principal
            __cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {TABLE_NAME} (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    cnpj TEXT NOT NULL,
                    razao_social TEXT,
                    fantasia TEXT,

                    endereco TEXT,
                    numero TEXT,
                    complemento TEXT,
                    bairro TEXT,
                    cep TEXT,

                    municipio TEXT NOT NULL,
                    estado TEXT NOT NULL,

                    bandeira TEXT,

                    produto TEXT NOT NULL,
                    unidade_medida TEXT NOT NULL,

                    preco_revenda REAL NOT NULL,

                    data_coleta DATE NOT NULL,

                    arquivo_origem TEXT,

                    criado_em DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Cria índice para facilitar consultas
            __cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_precos_localizacao
                ON precos_combustiveis (estado, municipio)
            """)

            __cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_precos_produto_data
                ON precos_combustiveis (produto, data_coleta)
            """)

            # Confirma as alterações
            __connection.commit()

            print("Tabela criada/verificada com sucesso!")

    # Exception
    except Exception as e:
        raise Exception(f"Falha ao criar a tabela no banco de dados: \n{e}")

# Cjeck
def check_tables():
    """
    Verifica as tabelas existentes no banco.
    """

    # TryCath
    try:

        with get_connection() as __connection:

            __cursor = __connection.cursor()

            __cursor.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                ORDER BY name
            """)

            __tables = __cursor.fetchall()

            print("\nTabelas disponíveis:")

            for __table in __tables:

                print(f"- {__table['name']}")

    # Exception
    except Exception as e:
        raise Exception(f"Falha ao verificar as tabelas no banco de dados: \n{e}")

# ==========================================
# MAIN
# ==========================================

# Main
def main():

    # TryCath
    try:

        print("\n================================")
        print("ESTRUTURA DO BANCO ANP")
        print("================================")
    
        create_tables()
        check_tables()

    # Exception
    except Exception as e:
        print(f"Falha ao rodar a criacao das tabelas no banco de dados: \n{e}")

# ==========================================
# RUN
# ==========================================

# Run
if __name__ == "__main__":
    main()