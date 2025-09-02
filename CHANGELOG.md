# Changelog - Sistema SEDUC

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

## [2.2.0] - 2025-01-02

### 🧹 Limpeza e Otimização
- **Remoção do módulo de relatórios PDF** (relatorio_pdf.py)
- **Limpeza de arquivos não utilizados** (temp_figs/, logs/, notebooks/, sql/, src/, _img/)
- **Simplificação do requirements.txt** (removidas dependências desnecessárias)
- **Atualização da documentação** para focar apenas no dashboard
- **Estrutura do projeto simplificada** e mais limpa

### Removido
- `relatorio_pdf.py` - Gerador de relatórios em PDF
- `relatorio_contratos.pdf` - Arquivo de exemplo
- `read_me2.png` - Imagem do relatório
- `config.py` - Configurações não utilizadas
- `exemplo_dados.csv` - Arquivo de exemplo
- `USAGE.md` - Documentação não utilizada
- `README_DEPLOY.md` - Documentação duplicada
- Diretórios vazios e não utilizados

## [2.1.0] - 2025-01-02

### ✅ Deploy em Produção
- **Deploy realizado com sucesso no Google Cloud Run**
- **URL pública ativa**: https://seduc-contratos-804677531336.southamerica-east1.run.app
- **Instância sempre ativa** (min-instances=1)
- **HTTPS automático** e acesso público controlado
- **Imagem Docker imutável** com dados embutidos
- **Versões pinadas** para máxima estabilidade

### Adicionado
- Configuração completa de deploy no Google Cloud Run
- Dockerfile otimizado para produção
- Scripts de deploy automatizado (`deploy.sh`)
- Documentação completa de deploy (`DEPLOY_CLOUD.md`)
- Monitoramento e logs no Google Cloud Console

## [2.0.0] - 2025-01-XX

### Adicionado
- Sistema completo de gestão de contratos
- Dashboard interativo com Dash/Plotly
- Sistema de projeções e forecasting
- Análise de risco e priorização de contratos
- Documentação completa de uso e deploy

### Alterado
- Foco principal mudou para contratos e projeções
- Removidas funcionalidades de pesquisas e licitações
- Interface modernizada e profissional
- Sistema de cores padronizado

### Removido
- Módulos de análise de pesquisas
- Sistema de licitações
- Gerador de relatórios em PDF (relatorio_pdf.py)
- Funcionalidades não relacionadas a contratos
- Arquivos e diretórios não utilizados (temp_figs/, logs/, notebooks/, sql/, src/, _img/)

### Arquivos Principais
- `dashboard.py` - Dashboard interativo principal
- `requirements.txt` - Dependências atualizadas
- `Dockerfile` - Imagem containerizada
- `deploy.sh` - Script de deploy automatizado

## [1.0.0] - 2024-XX-XX

### Adicionado
- Sistema inicial de dashboards para SEDUC
- Análise de pesquisas quinzenais/mensais
- Módulo de licitações
- Funcionalidades básicas de ML

### Arquivos
- Dashboard básico
- Análise de dados educacionais
- Sistema de pesquisas

---

## Notas de Versão

### v2.0.0
Esta é uma versão major que representa uma mudança significativa no foco do projeto. O sistema agora é especializado em:
- Gestão de contratos
- Análise preditiva
- Relatórios executivos
- Projeções temporais

### Compatibilidade
- Python 3.8+
- Requer arquivo "Base CED" para funcionamento
- Dependências atualizadas para versões mais recentes

### Migração
Para usuários da v1.0.0:
1. Faça backup dos dados existentes
2. Instale novas dependências
3. Configure arquivo "Base CED"
4. Teste funcionalidades antes de produção

---

## Próximas Versões

### v2.1.0 (Planejado)
- Autenticação de usuários
- Múltiplas bases de dados
- API REST para integração
- Sistema de notificações

### v2.2.0 (Planejado)
- Machine Learning avançado
- Análise de sentimento
- Integração com sistemas externos
- Dashboard mobile

---

*Mantenha este arquivo atualizado com todas as mudanças significativas*
