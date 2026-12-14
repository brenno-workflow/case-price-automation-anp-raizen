
# ==========================================
# LIBS
# ==========================================

import pandas as pd

from pathlib import Path


# ==========================================
# GLOBAL
# ==========================================

# Diretorio principal
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Diretorio dos arquivos
DATA_RAW_DIR = PROJECT_ROOT / "data/raw"


# ==========================================
# MAIN
# ==========================================

# Main
def main():
    """
    Inspeciona a estrutura original da planilha ANP.
    """

    # Localizar arquivos
    __files = sorted(
        DATA_RAW_DIR.glob("*.xlsx")
    )

    # Verificar arquivos
    if not __files:
        print("Nenhum arquivo encontrado.")
        return

    # Selecionar primeiro arquivo
    __file_path = __files[0]

    # Ler planilha utilizando a linha 9 como cabecalho
    __df = pd.read_excel(
        __file_path,
        sheet_name="POSTOS REVENDEDORES",
        header=9,
        dtype={
            "CNPJ": "string",
            "CEP": "string"
        }
    )

    # Exibir informacoes
    print("\n================================")
    print("ESTRUTURA DA PLANILHA")
    print("================================")

    print(f"\nArquivo: {__file_path.name}")

    print(f"\nDimensoes: {__df.shape}")

    print("\nColunas:")
    print(__df.columns.tolist())

    print("\nTipos de dados:")
    print(__df.dtypes)

    print("\nPrimeiros registros:")
    print(__df.head(5).to_string())

    print("\nValores nulos:")
    print(__df.isnull().sum())

    print("\nProdutos encontrados:")
    print(__df["PRODUTO"].value_counts(dropna=False))

    print("\nPeriodo das coletas:")
    print("Inicio:", __df["DATA DA COLETA"].min())
    print("Fim:", __df["DATA DA COLETA"].max())


# ==========================================
# RUN
# ==========================================

if __name__ == "__main__":
    main()
