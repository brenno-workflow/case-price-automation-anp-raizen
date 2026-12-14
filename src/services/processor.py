# ==========================================
# LIBS
# ==========================================

import os
import ast
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv

# ==========================================
# GLOBAL
# ==========================================

# Diretorio da pasta
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Carregar variaveis do ambiente
load_dotenv(PROJECT_ROOT / ".env")

# Diretorio das tabelas
DATA_RAW_DIR = PROJECT_ROOT / os.getenv("DATA_RAW_DIR", "data/raw")
DATA_PROCESSED_DIR = PROJECT_ROOT / os.getenv("DATA_PROCESSED_DIR", "data/processed")
OUTPUT_FILE = DATA_PROCESSED_DIR / "anp_consolidated.csv"

# Tabelas
SHEET_NAME = os.getenv("SHEET_NAME") 
HEADER_ROW = int(os.getenv("HEADER_ROW", "9"))
EXPECTED_COLUMNS = ast.literal_eval(os.getenv("EXPECTED_COLUMNS", "[]"))

print("\n================================")
print("CONFIGURAÇÕES CARREGADAS")
print("================================")

print("SHEET_NAME:", SHEET_NAME, type(SHEET_NAME))
print("HEADER_ROW:", HEADER_ROW, type(HEADER_ROW))
print("EXPECTED_COLUMNS:", EXPECTED_COLUMNS, type(EXPECTED_COLUMNS))
print("Quantidade de colunas:", len(EXPECTED_COLUMNS))

# ==========================================
# FUNCTIONS
# ==========================================

# Read
def read_file(__file_path):
    """
    Leitura de uma planilha da ANP.
    """

    # TryCath
    try:

        # Dataframe
        __df = pd.read_excel(
            __file_path,
            sheet_name=SHEET_NAME,
            header=HEADER_ROW,
            dtype={"CNPJ": "string", "CEP": "string"}
        )

        # Padroniza os nomes das colunas
        __df.columns = [str(__column).strip().upper() for __column in __df.columns]

        # Return
        return __df

    # Exception
    except Exception as e:
        raise Exception(f"Falha ao ler os arquivos: \n{e}")

# Validate
def validate_columns(__df, __file_path):
    """
    Verifica se a planilha possui todas as colunas.
    """

    # TryCath
    try:

        # Verificar se alguma coluna esta ausente ou a mais
        __missing_columns = [__column for __column in EXPECTED_COLUMNS if __column not in __df.columns]
        __extra_columns = [__column for __column in __df.columns if __column not in EXPECTED_COLUMNS]
        if __missing_columns or __extra_columns:
            print(f"\nERRO DE ESTRUTURA: {__file_path.name}")
            if __missing_columns:
                print("Colunas ausentes:", __missing_columns)
            if __extra_columns:
                print("Colunas adicionais:", __extra_columns)

            # Return
            return False

        # Return
        return True

    # Exception
    except Exception as e:
        raise Exception(f"Falha ao validar as colunas dos arquivos: \n{e}")

# Clear
def clear_dataframe(__df):
    """
    Limpa e padroniza os registros.
    """

    # TryCath
    try:

        # Remove linhas completamente vazias
        __df = __df.dropna(how="all").copy()

        # Remover espacos (trim/strip)
        __text_columns = __df.select_dtypes(include=["object", "string"]).columns
        for __column in __text_columns:
            __df[__column] = (__df[__column].astype("string").str.strip())
            __df[__column] = __df[__column].replace("", pd.NA)

        # Garante os tipos corretos
        __df["CNPJ"] = __df["CNPJ"].astype("string")
        __df["CEP"] = __df["CEP"].astype("string")

        # Converte preço para número
        __df["PREÇO DE REVENDA"] = pd.to_numeric(__df["PREÇO DE REVENDA"], errors="coerce")

        # Converte data para datetime
        __df["DATA DA COLETA"] = pd.to_datetime(__df["DATA DA COLETA"], errors="coerce")

        # Return
        return __df

    # Exception
    except Exception as e:
        raise Exception(f"Falha ao limpar as colunas dos arquivos: \n{e}")

# Process
def process_file(__file_path):
    """
    Processa o arquivo.
    """

    # TryCath
    try:

        # Lê a planilha
        print(f"\nProcessando: {__file_path.name}")
        __df = read_file(__file_path)

        # Valida a estrutura
        if not validate_columns(__df, __file_path):
            return None

        # Mantém somente as colunas esperadas
        __df = __df[EXPECTED_COLUMNS].copy()

        # Realiza a limpeza
        __df = clear_dataframe(__df)

        # Adiciona rastreabilidade da origem
        __df["ARQUIVO_ORIGEM"] = __file_path.name
        print(f"Registros processados: {len(__df)}")

        # Return
        return __df

    # Exception
    except Exception as e:
        raise Exception(f"Falha ao processar os arquivos: \n{e}")

# Consolidate
def consolidate_files():
    """
    Agrupa todos os arquivos.
    """

    # TryCath
    try:

        # Localiza os arquivos disponíveis
        __files = sorted(DATA_RAW_DIR.glob("*.xlsx"))
        if not __files:
            print("\nNenhum arquivo Excel encontrado.")
            return None

        # Processando
        print("\n================================")
        print("INICIANDO PROCESSAMENTO ANP")
        print("================================")

        # Lista para armazenar os DataFrames
        print(f"\nArquivos encontrados: {len(__files)}")
        __dataframes = []

        # Contadores
        __processed_files = 0
        __failed_files = 0

        # Processa cada arquivo
        for __file_path in __files:

            # TryCath
            try:
                __df = process_file(__file_path)
                if __df is not None:
                    __dataframes.append(__df)
                    __processed_files += 1
                else:
                    __failed_files += 1

            # Exception
            except Exception as __error:
                __failed_files += 1
                print(f"\nFalha ao processar {__file_path.name}")
                print(f"Erro: {__error}")

        # Verifica se existem dados processados
        if not __dataframes:
            print("\nNenhum arquivo foi processado com sucesso.")
            return None

        # Consolida todos os DataFrames
        __df_final = pd.concat(__dataframes, ignore_index=True)

        # Ordena os registros por data
        __df_final = __df_final.sort_values(by=["DATA DA COLETA", "ESTADO", "MUNICÍPIO", "PRODUTO"]).reset_index(drop=True)

        # Verifica possíveis duplicidades
        __duplicate_columns = ["CNPJ", "PRODUTO", "DATA DA COLETA"]
        __duplicates = __df_final.duplicated(subset=__duplicate_columns, keep=False)
        __duplicate_count = int(__duplicates.sum())

        # Cria a pasta de destino
        DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

        # Exporta a base consolidada
        __df_final.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

        # Exibe o resumo
        print("\n================================")
        print("RESUMO DO PROCESSAMENTO")
        print("================================")

        print(f"\nArquivos encontrados: {len(__files)}")
        print(f"Arquivos processados: {__processed_files}")
        print(f"Arquivos com falha: {__failed_files}")

        print(f"\nTotal de registros: {len(__df_final)}")
        print(f"Possíveis registros duplicados: {__duplicate_count}")

        print("\nPeríodo das coletas:")
        print("Início:", __df_final["DATA DA COLETA"].min())
        print("Fim:", __df_final["DATA DA COLETA"].max())

        print("\nProdutos:")
        print(__df_final["PRODUTO"].value_counts())

        print("\nArquivo gerado:")
        print(OUTPUT_FILE)

        # Return
        return __df_final

    # Exception
    except Exception as e:
        raise Exception(f"Falha ao consolidar os arquivos: \n{e}")

# ==========================================
# MAIN
# ==========================================

# Main
def main():

    # TryCath
    try:

        # Consolida os arquivos
        consolidate_files()

    # Exception
    except Exception as e:
        print(f"Falha ao rodar o processamento dos arquivos: \n{e}")

# ==========================================
# RUN
# ==========================================

# Run
if __name__ == "__main__":
    main()
