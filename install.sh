#!/bin/bash

# Script de instalação automática - Sistema SEDUC
echo "🚀 Instalando Sistema SEDUC..."

# Verificar se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Instale Python 3.8+ primeiro."
    exit 1
fi

echo "✅ Python 3 encontrado: $(python3 --version)"

# Criar ambiente virtual se não existir
if [ ! -d "venv" ]; then
    echo "📦 Criando ambiente virtual..."
    python3 -m venv venv
fi

# Ativar ambiente virtual
echo "🔧 Ativando ambiente virtual..."
source venv/bin/activate

# Atualizar pip
echo "⬆️ Atualizando pip..."
pip install --upgrade pip

# Instalar dependências
echo "📚 Instalando dependências..."
pip install -r requirements.txt

# Verificar instalação
echo "🔍 Verificando instalação..."
python -c "import dash, plotly, pandas, numpy; print('✅ Todas as dependências instaladas com sucesso!')"

echo ""
echo "🎉 Instalação concluída!"
echo ""
echo "Para executar o dashboard:"
echo "1. source venv/bin/activate"
echo "2. python dashboard.py"
echo ""
echo "Para gerar relatório PDF:"
echo "1. source venv/bin/activate"
echo "2. python relatorio_pdf.py"
echo ""
echo "⚠️  Certifique-se de que o arquivo 'Dados CED 12.08.csv' está na raiz do projeto!"
