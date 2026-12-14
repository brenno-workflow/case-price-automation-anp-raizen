# Acompanhamento de Preços de Combustíveis – ANP

Projeto desenvolvido em Python para coleta, tratamento, armazenamento e análise de preços de combustíveis praticados em postos de revenda no Brasil, utilizando dados públicos disponibilizados pela Agência Nacional do Petróleo, Gás Natural e Biocombustíveis (ANP).

A solução automatiza a obtenção dos arquivos, consolida os dados em uma base estruturada SQLite e disponibiliza indicadores de mercado por meio de um dashboard desenvolvido com Python e Tkinter.

## 1. Funcionalidades

- Coleta de arquivos públicos de preços de combustíveis da ANP.
- Download de arquivos históricos e novas atualizações.
- Leitura e consolidação dos arquivos coletados.
- Padronização e tratamento dos dados.
- Identificação e remoção de registros duplicados.
- Armazenamento em banco de dados SQLite.
- Processamento de indicadores de mercado.
- Visualização de preços por produto, bandeira, estado e município.
- Análise comparativa de preços e variações.
- Rankings e indicadores apresentados em dashboard interativo.

## 2. Tecnologias utilizadas

- **Python:** linguagem principal.
- **Pandas:** manipulação e tratamento de dados.
- **Requests:** comunicação HTTP e coleta dos arquivos.
- **BeautifulSoup:** extração de informações das páginas públicas.
- **OpenPyXL:** leitura de arquivos Excel.
- **SQLite:** armazenamento estruturado dos dados.
- **Tkinter:** interface gráfica.
- **Matplotlib:** geração dos gráficos.

As dependências completas e suas respectivas versões estão disponíveis no arquivo `requirements.txt`.

## 3. Estrutura do projeto

```text
price-automation/
│
├── data/
│   ├── database/
│   │   └── anp.db
│   │
│   ├── processed/
│   │   └── anp_consolidated.csv
│   │
│   └── raw/
│       └── arquivos originais da ANP
│
├── src/
│   ├── api/
│   │   └── anp.py
│   │
│   ├── dashboard/
│   │   ├── indicators/
│   │   ├── app.py
│   │   ├── charts.py
│   │   ├── components.py
│   │   ├── config.py
│   │   ├── data_access.py
│   │   ├── filters.py
│   │   ├── rankings.py
│   │   └── updater_ui.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   ├── loader.py
│   │   └── schema.py
│   │
│   ├── services/
│   │   ├── analytics.py
│   │   ├── processor.py
│   │   └── update.py
│   │
│   └── test/
│
├── .venv/
├── requirements.txt
├── executar.bat
└── README.md
```

## 4. Pré-requisitos

Antes de executar o projeto, é necessário ter:

- Windows 10 ou superior.
- Python instalado e disponível no PATH.
- Conexão com a internet para realizar a coleta dos dados da ANP.

## 5. Instalação

Abra o terminal na pasta raiz do projeto.

### 5.1. Criar ambiente virtual

```powershell
python -m venv .venv
```

### 5.2. Ativar ambiente virtual

```powershell
.venv\Scripts\activate
```

### 5.3. Instalar dependências

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Após a instalação, o ambiente estará preparado para executar a aplicação.

## 6. Execução da automação de coleta

A coleta dos dados é realizada pelo módulo `src/api/anp.py`.

Para executar a rotina de coleta, utilize o comando:

```powershell
python -m src.api.anp
```

A rotina consulta a fonte pública da ANP, identifica os arquivos disponibilizados e realiza o download dos dados conforme as regras implementadas no módulo.

Os arquivos originais são armazenados em:

```text
data/raw/
```

**Observação:** a coleta depende da disponibilidade dos arquivos e dos serviços públicos da ANP. O tempo de execução pode variar conforme a quantidade de dados e a conexão com a internet.

## 7. Processamento e atualização da base

Após a coleta, os dados passam pelas etapas de leitura, consolidação, padronização e tratamento.

O processamento é implementado nos módulos:

- `src/services/processor.py`: processamento e consolidação dos dados.
- `src/database/schema.py`: estrutura do banco de dados.
- `src/database/loader.py`: carregamento dos registros.
- `src/database/connection.py`: conexão com o SQLite.
- `src/services/update.py`: rotina de atualização.

Os dados consolidados são armazenados em:

```text
data/processed/anp_consolidated.csv
```

A base estruturada é armazenada em:

```text
data/database/anp.db
```

O banco SQLite centraliza as informações utilizadas pelo dashboard.

**Importante:** execute as etapas de coleta e processamento conforme a sequência e os comandos implementados nos módulos. A abertura do dashboard não deve ser confundida com a execução da coleta.

## 8. Execução do dashboard

O dashboard foi desenvolvido em Python utilizando Tkinter.

Para executá-lo pelo terminal, utilize:

```powershell
python -m src.dashboard.app
```

A interface permite consultar os dados processados e visualizar indicadores de mercado por meio de filtros e gráficos.

O dashboard utiliza a base SQLite localizada em `data/database/anp.db`.

## 9. Execução simplificada pelo arquivo BAT

Para facilitar a inicialização do dashboard, foi disponibilizado o arquivo:

```text
executar.bat
```

Com o ambiente virtual e as dependências previamente configurados:

1. Acesse a pasta raiz do projeto.
2. Dê dois cliques no arquivo `executar.bat`.
3. Aguarde a inicialização do dashboard.

O arquivo executa automaticamente o aplicativo utilizando o Python do ambiente virtual `.venv`.

Não é necessário ativar manualmente o ambiente virtual ou digitar comandos no terminal.

**Observação:** o arquivo BAT inicia somente o dashboard. A coleta e o processamento dos dados devem ser executados separadamente.

## 10. Arquivos de dados e versionamento

O projeto utiliza SQLite para armazenar os dados coletados e tratados.

Arquivo:

```text
data/database/anp.db
```

A utilização de um banco local permite consultas estruturadas, armazenamento persistente e integração direta com os módulos de análise e visualização.

Por questões de tamanho e gerenciamento do repositório, os arquivos de dados gerados durante a execução da automação não são versionados no GitHub.

Os seguintes arquivos são ignorados pelo .gitignore:

data/database/anp.db: banco de dados SQLite utilizado pela aplicação.

data/processed/anp_consolidated.csv: arquivo CSV com os dados consolidados.

Esses arquivos são gerados localmente durante a execução das rotinas de coleta e processamento.

Para obter a base de dados, execute os procedimentos descritos nas seções de coleta e processamento deste documento.

Os arquivos originais disponibilizados pela ANP também podem ser obtidos diretamente na fonte pública, por meio da rotina de coleta.

Importante: o dashboard depende da existência do banco data/database/anp.db. Portanto, antes de abrir o aplicativo pela primeira vez, é necessário executar as etapas de coleta, processamento e carregamento da base de dados.

## 11. Fonte dos dados

Os dados utilizados são provenientes das publicações públicas de levantamento de preços de combustíveis disponibilizadas pela ANP.

Portal institucional:

https://www.gov.br/anp/

Os arquivos coletados contemplam informações de preços de revenda por período, produto e localização, conforme a disponibilidade da fonte.

## 12. Considerações e limitações

- A abrangência e a atualização dos dados dependem da publicação dos arquivos pela ANP.
- A consistência dos indicadores depende da qualidade e da disponibilidade dos registros coletados.
- Comparações específicas entre bandeiras dependem da existência de registros correspondentes na base.
- O cálculo de margem depende da disponibilidade de dados comparáveis de preços de distribuição.
- A geração automatizada de recomendações por LLM e o envio de e-mails constituem possibilidades de evolução da solução, caso ainda não estejam implementados.

## 13. Execução resumida

| Operação | Comando |
|---|---|
| Criar ambiente virtual | `python -m venv .venv` |
| Ativar ambiente | `.venv\Scripts\activate` |
| Instalar dependências | `pip install -r requirements.txt` |
| Executar coleta | `python -m src.api.anp` |
| Executar dashboard | `python -m src.dashboard.app` |
| Abrir dashboard pelo Windows | `executar.bat` |

---

**Projeto:** Acompanhamento de Preços de Combustíveis

**Linguagem:** Python

**Banco de dados:** SQLite

**Interface:** Tkinter

**Fonte de dados:** ANP – Agência Nacional do Petróleo, Gás Natural e Biocombustíveis