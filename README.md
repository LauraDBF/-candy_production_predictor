# Smart Retail & Operations Copilot

O objetivo deste projeto é criar um MVP (Minimum Viable Product) que auxilie nas operações de uma cafeteria chamada **Aufredo**. A nossa solução inclui previsão de vendas, gerenciamento eficiente do estoque e otimização de processos operacionais.

## Estrutura do Projeto

O projeto está organizado em pastas e arquivos Python. Aqui estão os principais componentes:

- **src/database.py**: Para interação com o banco de dados SQLite.
- **src/mock_ingestion.py**: Simula novos dias de vendas.
- **src/pipeline.py**: Orquestra o fluxo principal da aplicação.
- **app/main.py**: Interface web usando Streamlit.

## Como Executar

1. Clone o repositório:
    ```bash
    git clone https://github.com/your-repo/smart-retail.git
    cd smart-retail
    ```

2. Crie e ative um ambiente virtual (opcional, mas recomendado):
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    ```

3. Instale as dependências:
    ```bash
    pip install --upgrade pip
    pip install -r requirements.txt
    ```

4. Inicialize o banco de dados:
    ```bash
    python src/database.py create_tables
    ```

5. Execute a aplicação Streamlit:
    ```bash
    streamlit run app/main.py
    ```

## Configuração

O arquivo `bootstrap.json` contém as configurações iniciais para o treinamento do modelo. Ele define o tipo de modelo, a coluna objetivo, a data de previsão e hiperparâmetros.

```json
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
```

## Resultados Esperados

Nossas soluções devem proporcionar previsões precisas das vendas, ajudando a otimizar a gestão de estoque e aumentar a lucratividade da **Aufredo**.

---

## Interface Web Streamlit

A interface web foi criada usando Streamlit. Ela inclui uma sidebar com um botão para simular novos dias de vendas e várias abas, como:

- **Previsão**: Exibe as previsões de vendas com gráficos interativos.
- **Estoque**: Gerencia o estoque atual.
- **Escala 5x2**: Define a escala de trabalho.
- **Tributário**: Realiza cálculos tributários.

A logo da cafeteria "Aufredo" foi adicionada na interface web, mantendo o design corporativo e profissional.

---

Este projeto é uma iniciativa inovadora para ajudar nas operações eficientes de cafeterias. Se você tiver alguma dúvida ou precisar de mais ajuda, sinta-se à vontade para entrar em contato.
```