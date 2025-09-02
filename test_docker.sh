#!/bin/bash

# Script para testar o Docker localmente
echo "🐳 Testando build do Docker localmente..."

# Verificar se Docker está instalado
if ! command -v docker &> /dev/null; then
    echo "❌ Docker não encontrado."
    echo "   Instale: https://docs.docker.com/get-docker/"
    exit 1
fi

# Build da imagem
echo "🔨 Construindo imagem..."
docker build -t seduc-contratos .

if [ $? -eq 0 ]; then
    echo "✅ Build concluído com sucesso!"
    
    # Testar execução
    echo "🚀 Testando execução..."
    echo "   Dashboard será acessível em: http://localhost:8080"
    echo "   Para parar: Ctrl+C"
    echo ""
    
    docker run -p 8080:8080 seduc-contratos
else
    echo "❌ Erro no build do Docker"
    exit 1
fi
