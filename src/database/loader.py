
# ==========================================
# LIBS
# ==========================================

import sys
import pandas as pd

from pathlib import Path

# ==========================================
# PATH
# ==========================================

# Identifica o diretório src
SRC_DIR = Path(__file__).resolve().parents[1]

# Adiciona src ao caminho de importação
sys.path.append(str(SRC_DIR))

# Importa a conexão com o banco
from database.connection import get_connection


# ==========================================
# GLOBAL
# ==========================================

# Identifica a raiz do projeto
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Caminho do CSV consolidado
CSV_FILE = PROJECT_ROOT / "data" / "processed" / "anp_consolidated.csv"

# Quantidade de registros por lote
BATCH_SIZE = 10000

# Nome da tabela de destino
TABLE_NAME = "precos_combustiveis"


# ==========================================
# FUNCTIONS
# ==========================================

# Load
def load_csv_to_database():
    """
    Carrega a carga no banco de dados.
    """

    # TryCath
    try:

        # Verifica se o arquivo existe
        if not CSV_FILE.exists():
            raise FileNotFoundError(f"Arquivo CSV não encontrado: {CSV_FILE}")

        # Mapeia os nomes das colunas do CSV
        # para os nomes utilizados no banco
        __columns_mapping = {
            "CNPJ": "cnpj",
            "RAZÃO": "razao_social",
            "FANTASIA": "fantasia",
            "ENDEREÇO": "endereco",
            "NÚMERO": "numero",
            "COMPLEMENTO": "complemento",
            "BAIRRO": "bairro",
            "CEP": "cep",
            "MUNICÍPIO": "municipio",
            "ESTADO": "estado",
            "BANDEIRA": "bandeira",
            "PRODUTO": "produto",
            "UNIDADE DE MEDIDA": "unidade_medida",
            "PREÇO DE REVENDA": "preco_revenda",
            "DATA DA COLETA": "data_coleta",
            "ARQUIVO_ORIGEM": "arquivo_origem"
        }

        # Define as colunas de destino no SQLite
        __columns = list(__columns_mapping.values())

        # Monta os parâmetros da instrução SQL
        __placeholders = ", ".join(
            ["?"] * len(__columns)
        )

        # Monta a instrução de inserção
        __sql = f"""
            INSERT INTO {TABLE_NAME} (
                {", ".join(__columns)}
            )
            VALUES ({__placeholders})
        """

        # Contadores do processamento
        __total_inserted = 0
        __total_batches = 0

        print("\n================================")
        print("IMPORTACAO CSV PARA SQLITE")
        print("================================")

        print(f"Arquivo: {CSV_FILE}")
        print(f"Tamanho do lote: {BATCH_SIZE:,}")

        # Abre conexão com o banco
        with get_connection() as __connection:

            __cursor = __connection.cursor()

            # Limpa a tabela antes da carga completa.
            # Isso permite executar novamente a importação
            # sem acumular registros de execuções anteriores.
            __cursor.execute(
                f"DELETE FROM {TABLE_NAME}"
            )

            # Lê o CSV em blocos
            __reader = pd.read_csv(
                CSV_FILE,
                encoding="utf-8-sig",
                chunksize=BATCH_SIZE,
                dtype={
                    "CNPJ": "string",
                    "CEP": "string"
                },
                parse_dates=["DATA DA COLETA"]
            )

            # Processa cada bloco
            for __chunk in __reader:

                # Renomeia as colunas
                __chunk = __chunk.rename(
                    columns=__columns_mapping
                )

                # Mantém somente as colunas necessárias
                __chunk = __chunk[__columns]

                # Padroniza a data para o formato ISO
                __chunk["data_coleta"] = (
                    pd.to_datetime(
                        __chunk["data_coleta"],
                        errors="coerce"
                    ).dt.strftime("%Y-%m-%d")
                )

                # Converte os valores nulos para None
                # para que sejam aceitos pelo SQLite
                __chunk = __chunk.astype(object).where(
                    pd.notna(__chunk),
                    None
                )

                # Converte o DataFrame em registros
                __records = list(
                    __chunk.itertuples(
                        index=False,
                        name=None
                    )
                )

                # Insere os registros no banco
                __cursor.executemany(
                    __sql,
                    __records
                )

                # Atualiza os contadores
                __total_inserted += len(__records)
                __total_batches += 1

                print(
                    f"Lote {__total_batches}: "
                    f"{len(__records):,} registros inseridos"
                )

            # Confirma as alterações
            __connection.commit()

        print("\n================================")
        print("RESUMO DA IMPORTACAO")
        print("================================")

        print(f"Lotes processados: {__total_batches}")
        print(f"Registros inseridos: {__total_inserted:,}")

        print("\nImportação concluída com sucesso!")

        return __total_inserted

    # Exception
    except Exception as e:
        raise Exception(f"Falha ao verificar as tabelas no banco de dados: \n{e}")

# Count
def count_database_records():
    """
    Conta a quantidade total de registros no banco de dados.
    """

    # TryCath
    try:

        with get_connection() as __connection:

            __cursor = __connection.cursor()

            __cursor.execute(f"""
                SELECT COUNT(*)
                FROM {TABLE_NAME}
            """)

            __total = __cursor.fetchone()[0]

            print("\n================================")
            print("REGISTROS NO BANCO DE DADOS")
            print("================================")

            print(f"Total: {__total:,}")

            return __total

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
        print("DATABASE LOADER - ANP")
        print("================================")
        load_csv_to_database()
        count_database_records()

    # Exception
    except Exception as e:
        print(f"Falha ao rodar a carga das tabelas no banco de dados: \n{e}")

# ==========================================
# RUN
# ==========================================

# Run
if __name__ == "__main__":
    main()