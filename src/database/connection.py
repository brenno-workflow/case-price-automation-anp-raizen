# ==========================================
# LIBS
# ==========================================

import sqlite3

from pathlib import Path
from dotenv import load_dotenv
import os

# ==========================================
# GLOBAL
# ==========================================

# Diretorio da pasta
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Carregar variaveis do ambiente
load_dotenv(PROJECT_ROOT / ".env")

# Diretorio do banco de dados
DATABASE_DIR = PROJECT_ROOT / os.getenv("DATABASE_DIR", "data/database")
DATABASE_PATH = DATABASE_DIR / os.getenv("DATABASE_NAME", "anp.db")

# ==========================================
# FUNCTIONS
# ==========================================

# Create
def create_database():
    """
    Cria o banco de dados.
    """

    # TryCath
    try:

        # Cria o diretorio
        DATABASE_DIR.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(DATABASE_PATH):
            pass
        print(f"Banco de dados disponível: {DATABASE_PATH}")

    # Exception
    except Exception as e:
        raise Exception(f"Falha ao criar o banco de dados: \n{e}")

# Connect
def get_connection():
    """
    Conecta no banco de dados.
    """

    # TryCath
    try:

        # Cria o banco de dados
        create_database()

        # Abre a conexão
        __connection = sqlite3.connect(DATABASE_PATH)

        # Permite acessar as colunas pelo nome
        __connection.row_factory = sqlite3.Row

        # Return
        return __connection

    # Exception
    except Exception as e:
        raise Exception(f"Falha ao se conectar com o banco de dados: \n{e}")

# ==========================================
# MAIN
# ==========================================

# Main
if __name__ == "__main__":

    print("\n================================")
    print("TESTE DE CONEXAO SQLITE")
    print("================================")

    with get_connection() as __connection:
        __cursor = __connection.cursor()
        __cursor.execute("SELECT sqlite_version()")
        __version = __cursor.fetchone()[0]

        print("SQLite:", __version)
        print("Conexão estabelecida com sucesso!")

# ==========================================
# MAIN
# ==========================================

# Main
def main():

    # TryCath
    try:

        # Conectar ao banco
        print("\n================================")
        print("TESTE DE CONEXAO SQLITE")
        print("================================")
        with get_connection() as __connection:
            __cursor = __connection.cursor()
            __cursor.execute("SELECT sqlite_version()")
            __version = __cursor.fetchone()[0]
            print("SQLite:", __version)
            print("Conexão estabelecida com sucesso!")

    # Exception
    except Exception as e:
        print(f"Falha ao rodar a criacao e conexao com o banco de dados: \n{e}")

# ==========================================
# RUN
# ==========================================

# Run
if __name__ == "__main__":
    main()