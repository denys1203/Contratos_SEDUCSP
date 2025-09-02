# Deploy no Google Cloud Run - Sistema SEDUC

## ✅ **DEPLOY REALIZADO COM SUCESSO!**

**URL Ativa**: https://seduc-contratos-804677531336.southamerica-east1.run.app

Este documento contém instruções para fazer deploy do Sistema SEDUC no Google Cloud Run, garantindo uma URL estável que nunca quebra.

## 🎯 Objetivo

Criar uma URL pública e estável que:
- ✅ Nunca quebra ou expira
- ✅ Funciona dias/meses depois
- ✅ Tem HTTPS automático
- ✅ Instância sempre ativa
- ✅ Imagem imutável com dados embutidos

## 📋 Pré-requisitos

1. **Google Cloud CLI**: [Instalar](https://cloud.google.com/sdk/docs/install)
2. **Docker**: [Instalar](https://docs.docker.com/get-docker/)
3. **Conta Google Cloud**: [Criar conta](https://cloud.google.com/)

## 🚀 Deploy Automático

### Opção 1: Script Automático (Recomendado)
```bash
# Execute o script de deploy
./deploy.sh
```

### Opção 2: Comandos Manuais
```bash
# 1. Login no Google Cloud
gcloud auth login

# 2. Criar projeto
gcloud projects create seduc-contratos-$(date +%s)

# 3. Configurar projeto
gcloud config set project SEU_PROJETO_ID

# 4. Habilitar APIs
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com

# 5. Deploy
gcloud run deploy seduc-contratos \
  --source . \
  --region southamerica-east1 \
  --allow-unauthenticated \
  --min-instances=1 \
  --cpu 1 --memory 1Gi
```

## 🐳 Teste Local (Docker)

Antes do deploy, teste localmente:

```bash
# Testar build e execução
./test_docker.sh

# Ou manualmente:
docker build -t seduc-contratos .
docker run -p 8080:8080 seduc-contratos
```

Acesse: http://localhost:8080

## 🌐 Configuração de Domínio Personalizado

1. Acesse: [Google Cloud Console](https://console.cloud.google.com/run)
2. Selecione o serviço `seduc-contratos`
3. Vá em **Custom Domains**
4. Configure seu domínio (ex: `contratos.seudominio.com`)
5. O HTTPS será configurado automaticamente

## 📊 Monitoramento

### Verificar Status
```bash
gcloud run services describe seduc-contratos --region=southamerica-east1
```

### Ver Logs
```bash
gcloud logs read --service=seduc-contratos --limit=50
```

### Métricas
- Acesse: [Cloud Run Console](https://console.cloud.google.com/run)
- Visualize métricas de CPU, memória, requisições

## 🔧 Configurações Importantes

### Imagem Imutável
- ✅ CSV embutido na imagem
- ✅ Versões pinadas
- ✅ Build reproduzível

### Instância Sempre Ativa
- ✅ `--min-instances=1`
- ✅ Não "dorme" nunca
- ✅ Resposta imediata

### Segurança
- ✅ HTTPS automático
- ✅ Acesso público controlado
- ✅ Logs de acesso

## 💰 Custos

### Estimativa Mensal (Região: southamerica-east1)
- **CPU**: ~$15/mês (1 vCPU sempre ativo)
- **Memória**: ~$1.5/mês (1GB sempre ativo)
- **Requisições**: ~$0.40/milhão
- **Total estimado**: ~$17/mês

### Otimizações de Custo
- Use `--min-instances=0` para economizar (mas pode "dormir")
- Ajuste CPU/memória conforme necessário
- Monitore uso real no console

## 🚨 Troubleshooting

### Erro: "Project not found"
```bash
gcloud projects list
gcloud config set project SEU_PROJETO_ID
```

### Erro: "API not enabled"
```bash
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

### Erro: "Permission denied"
```bash
gcloud auth login
gcloud auth application-default login
```

### Build falha
```bash
# Verificar Dockerfile
docker build -t test .

# Verificar logs
gcloud builds log --stream
```

## 📱 Compartilhamento

Após o deploy, você terá uma URL como:
```
https://seduc-contratos-xxxxx-uc.a.run.app
```

Esta URL:
- ✅ Nunca expira
- ✅ Sempre funciona
- ✅ HTTPS automático
- ✅ Acessível de qualquer lugar

## 🔄 Atualizações

Para atualizar o sistema:
```bash
# Fazer alterações no código
# Commit no Git
git add .
git commit -m "Atualização do sistema"
git push

# Redeploy
./deploy.sh
```

## 📋 Checklist Final

- [ ] Google Cloud CLI instalado
- [ ] Projeto criado
- [ ] APIs habilitadas
- [ ] Deploy executado
- [ ] URL funcionando
- [ ] Domínio personalizado (opcional)
- [ ] Monitoramento configurado

---

**Resultado**: URL pública, estável e profissional que nunca quebra! 🎉
