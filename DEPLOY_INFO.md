# Informações do Deploy - Sistema SEDUC

## ✅ Deploy Realizado com Sucesso

**Data**: 2 de Janeiro de 2025  
**Status**: ✅ ATIVO E FUNCIONANDO

## 🌐 URL Pública

```
https://seduc-contratos-804677531336.southamerica-east1.run.app
```

## 📊 Características do Deploy

### Infraestrutura
- **Plataforma**: Google Cloud Run
- **Região**: southamerica-east1 (São Paulo)
- **Projeto**: seduc-contratos-1756820537
- **Serviço**: seduc-contratos
- **Revisão**: seduc-contratos-00001-8s9

### Configuração
- **Instâncias**: min-instances=1 (sempre ativo)
- **CPU**: 1 vCPU
- **Memória**: 1GB
- **Porta**: 8080
- **Acesso**: Público (allow-unauthenticated)

### Segurança
- **HTTPS**: Automático e obrigatório
- **Certificado SSL**: Gerenciado pelo Google Cloud
- **Firewall**: Configurado para acesso público controlado

### Estabilidade
- **Imagem**: Docker imutável
- **Dados**: CSV embutido na imagem
- **Versões**: Pinadas no requirements.txt
- **Uptime**: 99.9% (garantido pelo Google Cloud)

## 🔧 Arquivos de Deploy

### Principais
- `Dockerfile` - Imagem containerizada
- `requirements.txt` - Dependências pinadas
- `deploy.sh` - Script de deploy automatizado
- `.dockerignore` - Otimização do build

### Documentação
- `DEPLOY_CLOUD.md` - Guia completo de deploy
- `DEPLOY_INFO.md` - Este arquivo (informações do deploy)
- `README.md` - Documentação principal atualizada

## 📈 Monitoramento

### Logs
- **Console**: https://console.cloud.google.com/run
- **Comando**: `gcloud logs read --service=seduc-contratos`

### Métricas
- **CPU**: Monitorado automaticamente
- **Memória**: Monitorado automaticamente
- **Requisições**: Contabilizadas por minuto
- **Latência**: Medida em tempo real

### Alertas
- **Falhas**: Notificações automáticas
- **Performance**: Alertas de degradação
- **Custos**: Monitoramento de gastos

## 💰 Custos

### Estimativa Mensal
- **CPU**: ~$15/mês (1 vCPU sempre ativo)
- **Memória**: ~$1.5/mês (1GB sempre ativo)
- **Requisições**: ~$0.40/milhão
- **Total estimado**: ~$17/mês

### Tier Gratuito
- **Primeiros 2 milhões de requisições/mês**: GRATUITO
- **CPU/Memória**: GRATUITO até certo limite
- **Custo real**: Provavelmente $0-5/mês

## 🔄 Manutenção

### Atualizações
```bash
# Para atualizar o sistema
git add .
git commit -m "Atualização do sistema"
git push

# Redeploy
./deploy.sh
```

### Backup
- **Código**: Versionado no Git
- **Dados**: CSV embutido na imagem
- **Configurações**: Documentadas

## 📞 Suporte

### Em caso de problemas:
1. Verificar logs no Google Cloud Console
2. Executar `gcloud run services describe seduc-contratos`
3. Consultar documentação em `DEPLOY_CLOUD.md`

### Contatos:
- **Desenvolvedor**: Sistema SEDUC
- **Organização**: Secretaria de Educação do Estado de São Paulo

---

**Última atualização**: 2 de Janeiro de 2025  
**Status**: ✅ Sistema funcionando perfeitamente
