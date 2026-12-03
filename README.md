# ☕ Auredo Coffee — Smart Retail & Operations Copilot

O objetivo deste projeto é fornecer um MVP (Minimum Viable Product) robusto para auxiliar nas operações da cafeteria **Auredo**. A solução engloba previsão de vendas, gestão inteligente de estoque, alertas automatizados e análise de impacto tributário, tudo orquestrado por uma interface web interativa.

## 🏗️ Arquitetura do Sistema

A arquitetura foi desenhada para ser modular e resiliente, separando a ingestão, o processamento de dados (ETL), a modelagem e a visualização.

![Arquitetura do Projeto](Arquitetura_Sales_Coffee.drawio)

O fluxo de dados segue as seguintes etapas:

1. **Fonte**: Dados brutos em CSV (`data/raw/index_1.csv`).
2. **Ingestão**: Scripts Python (`src/mock_ingestion.py`) simulam a chegada de novos dados ou realizam a ingestão real.
3. **Armazenamento**: 
   - *DEV*: Banco SQLite local (`data/local_db/coffee_sales.db`).
   - *PRD*: PostgreSQL / BigQuery (preparado para escalar).
4. **Processamento**: O pipeline (`src/pipeline.py`) limpa os dados (duplicatas, outliers) e orquestra o treinamento dos modelos via `src/model_trainer.py`.
5. **Consumo**: Dashboard interativo em Streamlit (`app/main.py`), contendo as abas operacionais.
6. **Monitoramento**: Implementação de rastreamento de experimentos (ex: MLflow) e gráficos de saúde do modelo.

## 📂 Estrutura do Projeto

```text
auredo-coffee-smart-retail/
│
├── app/                      # Interface Web (Streamlit)
│   ├── components/           # Abas isoladas e modularizadas
│   │   ├── home.py
│   │   ├── tab_escala.py
│   │   ├── tab_estoque.py
│   │   ├── tab_previsao.py
│   │   ├── tab_tributario.py
│   │   └── tab_validacao.py
│   └── main.py               # Ponto de entrada da UI
│
├── config/
│   └── bootstrap.json        # Configurações iniciais de treinamento
│
├── data/
│   ├── local_db/             # Banco de dados SQLite (DEV)
│   │   └── coffee_sales.db
│   └── raw/                  # Dados brutos (CSVs e ZIPs)
│
├── EDA/                      # Notebooks de Análise Exploratória
│   ├── EDA-Candy-Production.ipynb
│   ├── EDA-Compatibilidade-3-Datasets.ipynb
│   └── EDA-Coffee-Sales.ipynb
│
├── models/
│   ├── registry/             # Metadados e versões dos modelos (P0.2)
│   ├── prophet_model.pkl
│   └── xgboost_model.pkl
│
├── src/                      # Core da Aplicação
│   ├── customer_analysis.py
│   ├── data_prep.py          # Limpeza, outliers e duplicatas (P1.1, P1.2)
│   ├── database.py           # Conexão com SQLite
│   ├── mock_ingestion.py     # Simulador de novos dias
│   ├── model_trainer.py      # Treino e governança de modelos (P0.2, P1.8)
│   └── pipeline.py           # Orquestração do ETL e Features (P1.5, P1.6)
│
├── tests/                    # Validação Automatizada (P1.4)
│   ├── test_pipeline.py
│   └── test_model.py         # Testes de modelo e promoção
│
├── .streamlit/
│   └── config.toml           # Tema visual da UI (P2.3)
├── Arquitetura_Sales_Coffee.drawio
├── build_local.sh
├── CHECKLIST.md              # Acompanhamento das melhorias (P0 a P2)
├── Makefile
├── README.md
└── requirements.txt          # Dependências fixadas (P0.1)

## 🚀 Como Executar
1. Preparação do Ambiente
Clone o repositório:

bash
git clone https://github.com/seu-usuario/auredo-coffee-smart-retail.git
cd auredo-coffee-smart-retail

Para facilitar o setup e garantir que todas as dependências e configurações de banco de dados estejam corretas, o projeto conta com um script de automação.

### 1. Setup Automatizado (Recomendado)

Execute o script de build local. Ele criará o ambiente virtual, instalará as dependências fixadas (evitando o crash de versões), criará as tabelas no banco SQLite e rodará a suíte de testes de validação.

```bash
chmod +x build_local.sh
./build_local.sh


3. Executando a Aplicação Web
Inicie o dashboard Streamlit:

bash
streamlit run app/main.py
A interface abrirá no seu navegador padrão (geralmente http://localhost:8501).

⚙️ Configuração (bootstrap.json)
O arquivo config/bootstrap.json centraliza os parâmetros dos modelos e do pipeline. Exemplo:

json
{
  "model": "Prophet",
  "target_column": "sales",
  "date_column": "date",
  "forecast_horizon": 30,
  "train_split_ratio": 0.8,
  "hyperparameters": {
    "seasonality_mode": "auto",
    "changepoint_prior_scale": 0.05,
    "mcmc_samples": 100
  }
}
🧪 Testes e Validação (P1.4)
A qualidade do modelo é garantida por uma suíte de testes automatizados antes da promoção para produção.

Para rodar os testes de dados (duplicatas, outliers) e de modelo (schema, predição):

bash
pytest tests/ -v
tests/test_pipeline.py: Valida se a limpeza de dados e a engenharia de features não estão corrompendo o dataset.

tests/test_model.py: Valida se o novo modelo gera previsões coerentes, se o schema está compatível e se as métricas (MAE, RMSE) justificam a sua promoção.

💻 Interface Web (Streamlit)
O dashboard foi repaginado (P2.3) e conta com tratamento de exceções robusto (P0.1) para não crashar caso um modelo .pkl esteja corrompido. As abas incluem:

Home: Visão geral de KPIs, vendas recentes e alertas rápidos.

Previsão: Gráficos de série temporal com faixa de confiança e tabela de impacto tributário (P2.2).

Estoque: Cálculo de ponto de pedido baseado em demanda e alertas visuais de estoque em nível crítico (P1.8, P1.9).

Validação: Painel comparativo entre modelo em produção e novo modelo (P1.4).

Escala 5x2: Gerenciamento de turnos.

Tributário: Análise detalhada de impostos.

🛠️ Governança e Boas Práticas
Estabilidade: Dependências fixadas e conexões com o banco de dados gerenciadas via context manager.

Versionamento de Modelos: Os arquivos .pkl são versionados e acompanhados de um metadata.json no diretório models/registry/, contendo hash do dataset, versão das libs e métricas.

Clean Architecture: A UI (Streamlit) não acessa o banco de dados ou os arquivos .pkl diretamente. Ela consome funções puras do pacote src/ e serviços de predição.

Este projeto é uma iniciativa inovadora para otimizar as operações da cafeteria Auredo, unindo engenharia de dados e inteligência artificial.