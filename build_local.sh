#!/bin/bash

echo "=== Iniciando Setup do Ambiente Virtual ==="

# 1. Cria a venv se ela não existir
if [ ! -d ".venv" ]; then
    echo "Criando ambiente virtual (.venv)..."
    python -m venv .venv
else
    echo "Ambiente virtual já existe."
fi

# 2. Ativa a venv (Comando para Git Bash no Windows)
echo "Ativando ambiente virtual..."
source .venv/Scripts/activate

# 3. Atualiza o pip
echo "Atualizando o pip..."
python -m pip install --upgrade pip

# 4. Instala as dependências
echo "Instalando dependências do requirements.txt..."
pip install -r requirements.txt

echo "=== Setup concluído com sucesso! ==="
echo "Para rodar o projeto, use: streamlit run app/main.py"