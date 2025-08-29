# 🚀 Deploy do Dashboard SEDUC no Render

## 📋 Pré-requisitos
- Conta no [Render.com](https://render.com) (gratuita)
- Repositório Git com o código

## 🛠️ Passos para Deploy

### 1. Preparar o Repositório
```bash
git add .
git commit -m "Preparando para deploy no Render"
git push origin main
```

### 2. Criar Serviço no Render
1. Acesse [dashboard.render.com](https://dashboard.render.com)
2. Clique em "New +" → "Web Service"
3. Conecte seu repositório GitHub
4. Configure:
   - **Name**: `seduc-dashboard`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn dashboard:server`
   - **Plan**: `Free`

### 3. Variáveis de Ambiente (Opcional)
- `PORT`: Render define automaticamente
- `CSV_PATH`: Caminho para o arquivo CSV (se necessário)

### 4. Deploy
- Clique em "Create Web Service"
- Aguarde o build (2-3 minutos)
- Seu dashboard estará disponível em: `https://seduc-dashboard.onrender.com`

## 🔧 Arquivos Importantes
- `dashboard.py` - Código principal
- `requirements.txt` - Dependências Python
- `Procfile` - Comando de inicialização
- `runtime.txt` - Versão do Python

## 📱 Compartilhamento
- **URL pública**: `https://seduc-dashboard.onrender.com`
- **WhatsApp**: A URL aparecerá com preview automático
- **Tracking**: Visitas são registradas automaticamente

## 🚨 Solução de Problemas
- **Build falha**: Verifique `requirements.txt`
- **App não inicia**: Verifique `Procfile`
- **Erro 500**: Verifique logs no Render

## 💡 Dicas
- O serviço gratuito "dorme" após 15 min de inatividade
- Para produção, considere planos pagos
- Mantenha o repositório atualizado
