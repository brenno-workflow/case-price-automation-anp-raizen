# ==========================================
# LIBS
# ==========================================

import sys

from pathlib import Path

# ==========================================
# PATH
# ==========================================

# Identifica o diretorio src
SRC_DIR = Path(__file__).resolve().parents[1]

# Adiciona src ao caminho de importacao
sys.path.append(str(SRC_DIR))

# Importa os modulos do projeto
from api import anp
from services import processor
from database import loader

# ==========================================
# FUNCTIONS
# ==========================================

# Update
def run_update():
    """
    Executa o fluxo completo de atualizacao dos dados ANP.
    """

    try:

        print("\n================================")
        print("ATUALIZACAO AUTOMATICA ANP")
        print("================================")

        # ======================================
        # ETAPA 1 - BUSCAR ARQUIVOS
        # ======================================

        print("\n[1/4] Buscando arquivos na ANP...")

        __files = anp.get_files()

        print(f"Arquivos encontrados: {len(__files)}")

        # ======================================
        # ETAPA 2 - FILTRAR ARQUIVOS
        # ======================================

        print("\n[2/4] Filtrando arquivos...")

        __files = anp.filter(__files)

        print(f"Arquivos dentro do periodo: {len(__files)}")

        if not __files:
            return {
                "success": True,
                "updated": False,
                "message": "Nenhum arquivo encontrado no periodo configurado."
            }

        # ======================================
        # ETAPA 3 - DOWNLOAD
        # ======================================

        print("\n[3/4] Baixando arquivos...")

        __download_result = anp.download_files(__files)

        print(
            f"Downloads: {__download_result['downloaded']}"
        )

        print(
            f"Arquivos existentes: {__download_result['skipped']}"
        )

        print(
            f"Falhas: {__download_result['errors']}"
        )

        # Se nao houver novos arquivos, nao precisa
        # reconstruir o CSV nem recarregar o banco.
        if __download_result["downloaded"] == 0:

            if __download_result["errors"] > 0:

                raise Exception(
                    "Nenhum arquivo novo foi baixado e ocorreram "
                    "falhas durante os downloads."
                )

            return {
                "success": True,
                "updated": False,
                "message": "Os dados já estão atualizados.",
                "download": __download_result
            }

        # ======================================
        # ETAPA 4 - PROCESSAMENTO
        # ======================================

        print("\n[4/4] Processando e atualizando o banco...")

        __df = processor.consolidate_files()

        if __df is None or __df.empty:

            raise Exception(
                "O processamento não gerou dados válidos."
            )

        # ======================================
        # ETAPA 5 - CARGA SQLITE
        # ======================================

        __inserted = loader.load_csv_to_database()

        __total = loader.count_database_records()

        # ======================================
        # RESULTADO
        # ======================================

        __message = (
            "Atualização concluída com sucesso!\n\n"
            f"Arquivos baixados: {__download_result['downloaded']}\n"
            f"Falhas de download: {__download_result['errors']}\n"
            f"Registros carregados: {__inserted:,}\n"
            f"Total no banco: {__total:,}"
        )

        if __download_result["errors"] > 0:

            __message += (
                "\n\nAtenção: alguns arquivos não puderam ser baixados."
            )

        print("\n" + __message)

        return {
            "success": True,
            "updated": True,
            "message": __message,
            "download": __download_result,
            "records": __total
        }

    except Exception as __error:

        print(f"\nFalha na atualizacao: {__error}")

        return {
            "success": False,
            "updated": False,
            "message": str(__error)
        }
