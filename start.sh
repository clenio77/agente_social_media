#!/bin/bash
# Script para iniciar o Assistente Pessoal Bot

echo "🚀 Iniciando Assistente Pessoal Bot..."

# Verifica se o ambiente virtual existe
if [ ! -d "venv" ]; then
    echo "📦 Criando ambiente virtual..."
    python3 -m venv venv
fi

# Ativa o ambiente virtual
echo "🔧 Ativando ambiente virtual..."
source venv/bin/activate

# Verifica se as dependências básicas estão instaladas
if ! python3 -c "import flask" 2>/dev/null; then
    echo "📥 Instalando dependências básicas..."
    pip install flask python-dotenv requests
fi

# Verifica se o .env existe
if [ ! -f ".env" ]; then
    echo "⚠️ Arquivo .env não encontrado!"
    echo "Copiando env.example para .env..."
    cp env.example .env
    echo "⚠️ Configure o TELEGRAM_BOT_TOKEN no arquivo .env"
fi

# Verifica se a porta está em uso
if lsof -Pi :5000 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "⚠️ Porta 5000 já está em uso!"
    echo "Parando processos antigos..."
    lsof -ti:5000 | xargs kill -9 2>/dev/null
    pkill -f "python3 app.py" 2>/dev/null
    sleep 2
fi

# Inicia o servidor
echo "✅ Iniciando servidor..."
echo "📍 Servidor rodando em http://localhost:5000"
echo "📱 Configure o webhook do Telegram apontando para seu servidor"
echo ""
echo "⚠️ Nota: Avisos sobre 'crewai' são normais se você não instalou dependências do Instagram"
echo "   Funcionalidades básicas (agenda/contatos) funcionam normalmente!"
echo ""
echo "Pressione Ctrl+C para parar"
echo ""

python3 app.py

