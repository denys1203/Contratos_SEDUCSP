# Guia de Deploy - SEDUC Dashboard

Este documento contém instruções detalhadas para deploy do sistema SEDUC em diferentes ambientes.

## Pré-requisitos

### Arquivos Obrigatórios
- **Base CED**: Arquivo CSV com dados de contratos (deve estar na raiz do projeto)
- **Python 3.8+**: Versão mínima recomendada
- **Dependências**: Todas as bibliotecas listadas em `requirements.txt`

### Estrutura de Arquivos
```
Publicar_Git/
├── Dados CED 12.08.csv      # Base de dados principal (OBRIGATÓRIO)
├── dashboard.py              # Dashboard interativo
├── relatorio_pdf.py          # Gerador de relatórios
├── requirements.txt          # Dependências
├── Procfile                 # Configuração Heroku
├── runtime.txt              # Versão Python
└── assets/                  # Recursos estáticos
```

## Deploy Local

### 1. Configuração do Ambiente
```bash
# Clone o repositório
git clone [URL_DO_REPOSITORIO]
cd Publicar_Git

# Crie ambiente virtual
python -m venv venv

# Ative o ambiente
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Instale dependências
pip install -r requirements.txt
```

### 2. Configuração dos Dados
- Coloque o arquivo "Base CED" na raiz do projeto
- Verifique se o nome do arquivo corresponde ao esperado em `dashboard.py` e `relatorio_pdf.py`
- Padrão esperado: `Dados CED 12.08.csv`

### 3. Execução
```bash
# Dashboard interativo
python dashboard.py

# Relatório em PDF
python relatorio_pdf.py
```

## Deploy em Produção (Heroku)

### 1. Configuração do Heroku
```bash
# Instale Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# Login
heroku login

# Crie o app
heroku create seu-app-seduc

# Configure variáveis de ambiente (se necessário)
heroku config:set PYTHON_VERSION=3.13.0
```

### 2. Deploy
```bash
# Adicione o remote do Heroku
heroku git:remote -a seu-app-seduc

# Commit das alterações
git add .
git commit -m "Deploy SEDUC Dashboard"

# Push para Heroku
git push heroku main
```

### 3. Verificação
```bash
# Abra o app
heroku open

# Verifique logs
heroku logs --tail
```

## Configurações Específicas

### Procfile
O `Procfile` está configurado para usar o Gunicorn como servidor WSGI:
```
web: gunicorn dashboard:server
```

### Runtime.txt
Especifica a versão do Python:
```
python-3.13.0
```

## Solução de Problemas

### Erro: "Arquivo não encontrado"
- Verifique se o arquivo "Base CED" está na raiz do projeto
- Confirme o nome exato do arquivo
- Verifique permissões de leitura

### Erro: Dependências não encontradas
```bash
# Reinstale dependências
pip install -r requirements.txt --force-reinstall

# Verifique versões
pip list
```

### Erro: Porta em uso
```bash
# Encerre processos Python
pkill -f python

# Ou especifique porta diferente
python dashboard.py --port 8051
```

## Monitoramento

### Logs do Sistema
- Os logs são exibidos no console durante execução
- Para produção, configure logging adequado

### Métricas de Performance
- Tempo de resposta do dashboard
- Tempo de geração de relatórios
- Uso de memória e CPU

## Segurança

### Recomendações
- Não exponha dados sensíveis em logs
- Use HTTPS em produção
- Configure autenticação se necessário
- Monitore acessos ao sistema

### Variáveis de Ambiente
```bash
# Configure em produção
export FLASK_ENV=production
export SECRET_KEY=sua_chave_secreta
```

## Backup e Recuperação

### Dados
- Mantenha backup da "Base CED"
- Configure backup automático se possível
- Documente estrutura dos dados

### Código
- Use controle de versão (Git)
- Mantenha branches de desenvolvimento
- Documente mudanças significativas

## Suporte

Para suporte técnico ou dúvidas sobre o deploy:
- Verifique logs de erro
- Consulte documentação das bibliotecas
- Entre em contato com a equipe de desenvolvimento

---

*Documentação de Deploy - Sistema SEDUC*
