#!/bin/bash

# Script para executar o Dashboard SEDUC
echo "🚀 Iniciando Dashboard SEDUC..."

# Verificar se o ambiente virtual existe
if [ ! -d "venv" ]; then
    echo "❌ Ambiente virtual não encontrado. Execute primeiro: ./install.sh"
    exit 1
fi

# Ativar ambiente virtual
echo "🔧 Ativando ambiente virtual..."
source venv/bin/activate

# Verificar se o arquivo de dados existe
if [ ! -f "Dados CED 12.08.csv" ]; then
    echo "❌ Arquivo 'Dados CED 12.08.csv' não encontrado!"
    echo "   Certifique-se de que o arquivo está na raiz do projeto."
    exit 1
fi

# Parar processos anteriores (se houver)
echo "🛑 Parando processos anteriores..."
pkill -f "python dashboard.py" 2>/dev/null || true
pkill -f "dash" 2>/dev/null || true

# Aguardar um momento
sleep 2

# Executar dashboard
echo "🎯 Executando dashboard..."
echo "📊 Dashboard será acessível em: http://localhost:8050"
echo "⏹️  Para parar: Ctrl+C"
echo ""

python dashboard.py
