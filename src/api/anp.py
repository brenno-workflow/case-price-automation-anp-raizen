# ==========================================
# LIBS
# ==========================================

import os
import requests
import re

from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, unquote
from dotenv import load_dotenv
from datetime import date, datetime
from dateutil.relativedelta import relativedelta

# ==========================================
# GLOBAL
# ==========================================

# Diretorio da pasta
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Carregar variaveis do ambiente
load_dotenv(PROJECT_ROOT / ".env")

# Configuracoes ANP
BASE_URL = os.getenv("ANP_BASE_URL")
USER_AGENT = os.getenv("ANP_USER_AGENT")
REQUEST_TIMEOUT = int(os.getenv("ANP_REQUEST_TIMEOUT", "30"))
FILE_TITLE_KEYWORD = os.getenv("ANP_FILE_TITLE_KEYWORD", "")
MONTHS_BACK = int(os.getenv("ANP_MONTHS_BACK", "12"))

# Diretorios
DATA_RAW_DIR = PROJECT_ROOT / os.getenv("DATA_RAW_DIR", "data/raw")

# Regex data
DATE_PATTERN = re.compile(r"(\d{1,2}/\d{1,2}/\d{4})\s+a\s+(\d{1,2}/\d{1,2}/\d{4})")

# Verificar variaveis
if not BASE_URL or not USER_AGENT or not FILE_TITLE_KEYWORD:
    raise ValueError("Ausencia de configuracoes obrigatorias no arquivo .env")
if MONTHS_BACK <= 0:
    raise ValueError("ANP_MONTHS_BACK deve ser maior que zero.")
if REQUEST_TIMEOUT <= 0:
    raise ValueError("ANP_REQUEST_TIMEOUT deve ser maior que zero.")

# ==========================================
# FUNCTION
# ==========================================

# Files
def get_files():
    """
    Acessa o site da ANP e busca os links para os arquivos de preco.
    """

    # TryCath
    try:

        # Fazer request
        __headers = {"User-Agent": USER_AGENT}
        __response = requests.get(
            BASE_URL,
            headers=__headers,
            timeout=REQUEST_TIMEOUT
        )

        # Verificar request
        __response.raise_for_status()
        __soup = BeautifulSoup(__response.text, "html.parser")

        # Listar arquivos
        __result = []
        __urls_found = set()
        for __link in __soup.find_all("a", href=True):

            # Titulo do link
            __title = __link.get_text(" ", strip=True)
            if FILE_TITLE_KEYWORD.lower() not in __title.lower():
                continue

            # Montar URL
            __file_url = urljoin(BASE_URL, __link["href"])
            if __file_url in __urls_found:
                continue

            # Salvar URL
            __urls_found.add(__file_url)

            # Verificar data
            __date_text = __link.find_previous(string=DATE_PATTERN)
            if not __date_text:
                print(f"Periodo nao identificado: {__title}")
                continue

            # Validar datas
            __date_match = DATE_PATTERN.search(str(__date_text))
            if not __date_match:
                continue

            # Listar arquivos
            __week_start = datetime.strptime(__date_match.group(1),"%d/%m/%Y").date()
            __week_end = datetime.strptime(__date_match.group(2),"%d/%m/%Y").date()
            __result.append({
                "title": __title,
                "url": __file_url,
                "week_start": __week_start,
                "week_end": __week_end
            })

        # Return
        return __result

    # Exception
    except Exception as e:
        raise Exception(f"Falha ao buscar os arquivos: \n{e}")

# Filter
def filter(files:list):
    """
    Filtra os arquivos por tempo.
    """

    # TryCath
    try:

        # Data atual
        __today = date.today()

        # Calcular data inicial
        __first_date = __today - relativedelta(months=MONTHS_BACK)

        # Listar arquivvos
        __result = []
        for __file in files:
            __last_date = __file["week_end"]
            if __last_date >= __first_date:
                __result.append(__file)

        # Return
        return __result

    # Exception
    except Exception as e:
        raise Exception(f"Falha ao filtrar os arquivos: \n{e}")

# Download
def download_files(files:list):
    """
    Baixa dos arquivos encontrados pela ANP.
    """

    # TryCath
    try:

        # Verificar diretorio existente
        DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)

        # Headers
        __headers = {"User-Agent": USER_AGENT}

        # Contadores
        __downloaded = 0
        __skipped = 0
        __errors = 0

        # Percorrer arquivos encontrados
        for __index, __file in enumerate(files, start=1):

            # Informacoes do arquivo
            __title = __file["title"]
            __url = __file["url"]
            __temp_path = None

            # TryCatch
            try:

                # Fazer requisicao
                __response = requests.get(
                    __url,
                    headers=__headers,
                    timeout=REQUEST_TIMEOUT,
                    stream=True
                )

                # Validar requisicao
                __response.raise_for_status()

                # Identificar nome do arquivo
                __content_disposition = __response.headers.get("Content-Disposition", "")

                # Verificar nome no header da resposta
                __filename_match = re.search(r"filename\*=UTF-8''([^;]+)|filename=\"?([^\";]+)", __content_disposition, re.IGNORECASE)

                # Verificar nome 
                if __filename_match:
                    __filename = (__filename_match.group(1) or __filename_match.group(2))
                    __filename = unquote(__filename)
                else:
                    __filename = Path(unquote(urlparse(__url).path)).name

                # Padronizar nome
                __filename = Path(__filename).name
                __filename = re.sub(r'[<>:"/\\|?*]', "_", __filename)

                # Nome nulo
                if not __filename:
                    __filename = f"arquivo_anp_{__index}"

                # Verificar se o arquivo ja existe
                __file_path = DATA_RAW_DIR / __filename
                if __file_path.exists():
                    print(f"[{__index}] Arquivo ja existente: ")
                    print(f"{__filename}")
                    __skipped += 1
                    continue

                # Criar arquivo temporario
                __temp_path = __file_path.with_name(__file_path.name + ".part")

                # Baixar arquivos
                with open(__temp_path, "wb") as __output:
                    for __chunk in __response.iter_content(chunk_size=8192):
                        if __chunk: __output.write(__chunk)

                # Renomear arquivo temporario
                os.replace(__temp_path, __file_path)

                # Contar arquivos baixados
                __downloaded += 1
                print(f"[{__index}] Download concluido: ")
                print(f"{__filename}")

            # Exception
            except Exception as e:

                # Deletar arquivo temporario
                if "__temp_path" in locals():
                    if __temp_path.exists():
                        __temp_path.unlink()

                # Contar erros
                __errors += 1
                print(f"[{__index}] Erro ao baixar ")
                print(f"{__title}: {e}")

            # Finalizar
            #finally:

            # Fechar resposta HTTP
            if "__response" in locals():
                __response.close()

        # Result
        __result = {"downloaded": __downloaded, "skipped": __skipped, "errors": __errors}

        # Return
        return __result

    # Exception
    except Exception as e:
        raise Exception(f"Falha ao baixar os arquivos: \n{e}")

# ==========================================
# MAIN
# ==========================================

# Main
def main():
    """
    Automacao para baixar arquivos de preco de combustivel do site da ANP
    """

    # TryCath
    try:

        # Buscar arquivos
        print("Buscando arquivos no site da ANP...\n")
        __files = get_files()
        print(f"Arquivos encontradas: {len(__files)}\n")

        # Filtrar por tempo
        __files = filter(__files)
        print(f"Arquivos filtrados: ")
        print(f"{len(__files)}")

        # Verificar arquivos
        if not __files:
            print("Nenhum arquivo encontrado.")
            return

        # Baixar arquivos
        print("Iniciando downloads...\n")
        __result = download_files(__files)

        # Exibir resultado
        print("\n================================")
        print("RESUMO DA AUTOMACAO")
        print("================================")
        print(f"Arquivos baixados: ")
        print(f"{__result['downloaded']}")
        print(f"Arquivos existentes: ")
        print(f"{__result['skipped']}")
        print(f"Falhas: ")
        print(f"{__result['errors']}")

    # Exception
    except Exception as e:
        print(f"Erro ao rodar a busca e download dos arquivos: \n{e}")

# ==========================================
# RUN
# ==========================================

# Run
if __name__ == "__main__":
    main()
