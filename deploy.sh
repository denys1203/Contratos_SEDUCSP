#!/bin/bash

# Script de Deploy para Google Cloud Run - Sistema SEDUC
echo "🚀 Deploy do Sistema SEDUC para Google Cloud Run"

# Verificar se gcloud está instalado
if ! command -v gcloud &> /dev/null; then
    echo "❌ Google Cloud CLI não encontrado."
    echo "   Instale: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Verificar se está logado
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q .; then
    echo "🔐 Fazendo login no Google Cloud..."
    gcloud auth login
fi

# Configurar projeto (substitua pelo seu projeto)
PROJECT_ID="seduc-contratos-$(date +%s)"
echo "📋 Projeto: $PROJECT_ID"

# Criar projeto se não existir
echo "🏗️  Criando projeto..."
gcloud projects create $PROJECT_ID --name="SEDUC Contratos" || echo "Projeto já existe"

# Configurar projeto
gcloud config set project $PROJECT_ID

# Habilitar APIs necessárias
echo "🔧 Habilitando APIs..."
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com

# Deploy no Cloud Run
echo "🚀 Fazendo deploy..."
gcloud run deploy seduc-contratos \
  --source . \
  --region southamerica-east1 \
  --allow-unauthenticated \
  --min-instances=1 \
  --cpu 1 --memory 1Gi \
  --port 8080 \
  --timeout 300 \
  --concurrency 10

# Obter URL
echo "🌐 Obtendo URL..."
URL=$(gcloud run services describe seduc-contratos --region=southamerica-east1 --format="value(status.url)")

echo ""
echo "✅ Deploy concluído com sucesso!"
echo "🌐 URL: $URL"
echo ""
echo "📋 Informações importantes:"
echo "   - Instância sempre ativa (min-instances=1)"
echo "   - HTTPS automático"
echo "   - Imagem imutável com CSV embutido"
echo "   - Versões pinadas para estabilidade"
echo ""
echo "🔧 Para configurar domínio personalizado:"
echo "   1. Acesse: https://console.cloud.google.com/run"
echo "   2. Selecione o serviço 'seduc-contratos'"
echo "   3. Vá em 'Custom Domains'"
echo "   4. Configure seu domínio"
echo ""
echo "📊 Para monitorar:"
echo "   gcloud run services describe seduc-contratos --region=southamerica-east1"
