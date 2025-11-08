#!/bin/bash
# Wrapper simples para executar o app sempre com venv ativado

cd "$(dirname "$0")"

if [ ! -d "venv" ]; then
    echo "❌ Ambiente virtual não encontrado!"
    echo "Execute primeiro: ./start.sh"
    exit 1
fi

# Verifica se a porta está em uso
if lsof -Pi :5000 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "⚠️ Porta 5000 já está em uso! Parando processos antigos..."
    lsof -ti:5000 | xargs kill -9 2>/dev/null
    pkill -f "python3 app.py" 2>/dev/null
    sleep 2
fi

source venv/bin/activate
python3 app.py

