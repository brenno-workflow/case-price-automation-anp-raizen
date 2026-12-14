
# ==========================================
# LIBS
# ==========================================
import pandas as pd
from pathlib import Path


# ==========================================
# GLOBAL
# ==========================================
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_RAW_DIR = PROJECT_ROOT / "data/raw"


# ==========================================
# MAIN
# ==========================================
def main():
    """
    Inspeciona a estrutura original de uma planilha da ANP.
    """

    # Localiza os arquivos Excel disponíveis
    __files = sorted(DATA_RAW_DIR.glob("*.xlsx"))

    if not __files:
        print("Nenhum arquivo encontrado.")
        return

    # Seleciona um arquivo para inspeção
    __file_path = __files[0]

    # Realiza a leitura considerando a linha 10 como cabeçalho
    __df = pd.read_excel(
        __file_path,
        sheet_name="POSTOS REVENDEDORES",
        header=9,
        dtype={
            "CNPJ": "string",
            "CEP": "string"
        }
    )

    # Exibe informações gerais
    print("\n================================")
    print("ESTRUTURA DA PLANILHA")
    print("================================")

    print(f"\nArquivo: {__file_path.name}")
    print(f"\nDimensões: {__df.shape}")

    # Exibe as colunas
    print("\nColunas:")
    print(__df.columns.tolist())

    # Exibe os tipos de dados
    print("\nTipos de dados:")
    print(__df.dtypes)

    # Exibe os primeiros registros
    print("\nPrimeiros registros:")
    print(__df.head(5).to_string())

    # Verifica valores nulos
    print("\nValores nulos:")
    print(__df.isnull().sum())

    # Identifica os produtos disponíveis
    print("\nProdutos encontrados:")
    print(__df["PRODUTO"].value_counts(dropna=False))

    # Verifica o período das coletas
    print("\nPeríodo das coletas:")
    print("Início:", __df["DATA DA COLETA"].min())
    print("Fim:", __df["DATA DA COLETA"].max())


# ==========================================
# RUN
# ==========================================
if __name__ == "__main__":
    main()
