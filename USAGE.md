# Manual de Uso - Sistema SEDUC

Este documento contém instruções detalhadas de uso para todas as funcionalidades do sistema SEDUC.

## Visão Geral

O Sistema SEDUC é composto por dois módulos principais:
1. **Dashboard Interativo**: Interface web para análise em tempo real
2. **Gerador de Relatórios**: Sistema automatizado de relatórios em PDF

## Módulo 1: Dashboard Interativo

### Execução
```bash
python dashboard.py
```

### Funcionalidades

#### 1. KPIs Principais
- **Valor Total**: Soma de todos os contratos ativos
- **Quantidade**: Número total de contratos
- **Vencimentos Próximos**: Valores e quantidades para 30, 60 e 90 dias

#### 2. Análise por Unidade Gestora
- Distribuição de contratos por UG
- Valores totais por unidade
- Contratos com vencimento próximo

#### 3. Projeções e Forecasting
- Análise de tendências temporais
- Identificação de padrões sazonais
- Previsões baseadas em dados históricos

#### 4. Visualizações Interativas
- Gráficos de barras
- Mapas de calor temporais
- Gráficos de dispersão
- Treemaps por área

### Navegação
- Use os filtros superiores para selecionar períodos
- Clique nos gráficos para detalhes
- Use o zoom e pan para explorar dados
- Exporte gráficos clicando no botão de download

## Módulo 2: Gerador de Relatórios

### Execução
```bash
python relatorio_pdf.py
```

### Funcionalidades

#### 1. Relatório Executivo
- **Visão Rápida**: Resumo executivo com KPIs principais
- **Análise por Área**: Top 5 áreas por valor contratual
- **Top Credores**: Principais fornecedores por valor
- **Gráficos Executivos**: Visualizações estáticas para apresentações

#### 2. Análise de Urgência
- **Priorização**: Top 15 contratos por risco (valor/tempo)
- **Categorização**: Urgente (≤30d), Atenção (31-90d), Planejamento (91-180d)
- **Métricas**: Percentual de vigência consumida, dias para vencimento

#### 3. Estrutura do PDF
- **Cabeçalho**: Logo, título, data e autor
- **Sumário Executivo**: KPIs e contexto institucional
- **Análises Detalhadas**: Tabelas e gráficos organizados
- **Prioridades**: Lista de contratos críticos

### Saída
- Arquivo: `relatorio_contratos.pdf`
- Localização: Raiz do projeto
- Formato: A4 profissional com cabeçalho institucional

## Configuração de Dados

### Arquivo Base CED
**Obrigatório**: `Dados CED 12.08.csv`

#### Estrutura Esperada
```csv
ID Contrato,ID Assunto,Unidade Gestora,Processo,Nº Contrato,Assunto Planejado,Natureza,Código de processo SemPapel/ SEI,Início da Vigência,Final da Vigência,Qtde Dias Vencimento Vigência,Valor do Contrato,Credor,CNPJ,Data Originária,Escolas Atendidas,Resumo,Justificativa,Status,Status do Contrato
```

#### Campos Críticos
- **ID Contrato**: Identificador único
- **Unidade Gestora**: UG responsável
- **Assunto Planejado**: Área do contrato
- **Início/Final da Vigência**: Datas de vigência
- **Valor do Contrato**: Valor em reais
- **Credor**: Fornecedor
- **Status**: Situação atual

### Validação de Dados
O sistema detecta automaticamente:
- Encoding do arquivo (UTF-8, Latin1)
- Separador de campos (vírgula, ponto e vírgula)
- Linha de cabeçalho
- Formato de datas brasileiro (dd/mm/aaaa)
- Valores monetários em reais

## Funcionalidades Avançadas

### 1. Sistema de Projeções
- **Modelos Estatísticos**: Holt-Winters para séries temporais
- **Detecção de Padrões**: Sazonalidade e tendências
- **Alertas Inteligentes**: Baseados em análise preditiva

### 2. Análise de Risco
- **Score de Risco**: Valor ÷ dias para vencimento
- **Categorização Automática**: Por prazo e valor
- **Priorização Inteligente**: Contratos críticos primeiro

### 3. Exportação de Dados
- **Gráficos PNG**: Alta resolução para apresentações
- **Relatórios PDF**: Profissionais e institucionais
- **Dados Estruturados**: Para análise externa

## Solução de Problemas

### Erro: "Arquivo não encontrado"
**Sintoma**: Sistema não consegue carregar dados
**Solução**: 
1. Verifique se `Dados CED 12.08.csv` está na raiz
2. Confirme nome exato do arquivo
3. Verifique permissões de leitura

### Erro: "Encoding não suportado"
**Sintoma**: Caracteres especiais corrompidos
**Solução**:
1. Salve arquivo em UTF-8
2. Verifique se não há caracteres especiais no cabeçalho

### Erro: "Dependências não encontradas"
**Sintoma**: Falha na importação de bibliotecas
**Solução**:
```bash
pip install -r requirements.txt
pip install --upgrade pip
```

### Dashboard não carrega
**Sintoma**: Erro 500 ou página em branco
**Solução**:
1. Verifique logs no console
2. Confirme se porta 8050 está livre
3. Verifique se arquivo CSV é válido

## Dicas de Uso

### Para Gestores
- Use o dashboard para monitoramento diário
- Gere relatórios mensais para reuniões
- Monitore contratos com vencimento próximo

### Para Analistas
- Explore dados com filtros interativos
- Exporte gráficos para apresentações
- Use projeções para planejamento

### Para Técnicos
- Configure ambiente virtual
- Mantenha dependências atualizadas
- Monitore logs de erro

## Personalização

### Cores e Estilo
- Edite `config.py` para alterar cores
- Modifique templates de gráficos
- Personalize cabeçalho do PDF

### Novos Gráficos
- Adicione funções em `dashboard.py`
- Configure callbacks Dash
- Atualize layout HTML

### Novos Relatórios
- Modifique `relatorio_pdf.py`
- Adicione novas seções
- Personalize estilos PDF

## Suporte e Manutenção

### Logs do Sistema
- Console: Durante execução
- Arquivo: `logs/seduc.log`
- Nível: INFO por padrão

### Atualizações
- Mantenha repositório atualizado
- Verifique novas versões das bibliotecas
- Teste em ambiente de desenvolvimento

### Backup
- Mantenha cópia da Base CED
- Versionamento do código
- Documentação de mudanças

---

*Manual de Uso - Sistema SEDUC v2.0*
