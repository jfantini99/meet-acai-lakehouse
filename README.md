# Meet Açaí Lakehouse 🫐

Pipeline completo de engenharia de dados para a Meet Açaí, uma empresa fictícia de açaí com loja própria e gôndolas no Carrefour, usando uma arquitetura Medallion no Databricks Free Edition.

## Visão geral

Este projeto demonstra como transformar dados fictícios de vendas em um fluxo de análise de negócio com Bronze, Silver e Gold, com foco em qualidade de dados, lineage e visualização de métricas operacionais.

## Arquitetura

```mermaid
flowchart LR
    A[CSVs de origem<br/>produtos.csv / lojas.csv / vendas.csv] --> B[Volume Unity Catalog]
    B --> C[Bronze<br/>dados crus + lineage]
    C --> D[Silver<br/>limpeza, deduplicação, casts, qualidade]
    D --> E[Gold<br/>faturamento, margem, comparativos]
    E --> F[Análises e dashboards]
```

## Camadas do pipeline

### Bronze
- Carregamento dos arquivos CSV em um Volume Unity Catalog.
- Preservação dos dados originais, com metadados básicos de lineage e rastreabilidade.
- Ideal para auditoria e reprocessamento.

### Silver
- Deduplicação de vendas.
- Normalização de datas com `try_to_date` para suportar formatos mistos como `YYYY-MM-DD` e `DD/MM/YYYY`.
- Casts de tipos (quantidade, preço, valor total).
- Filtros de qualidade para remover ou marcar registros inválidos.

### Gold
- Faturamento mensal por loja.
- Margem por produto com base em custo e preço de venda.
- Comparativo entre loja própria e gôndolas Carrefour.

## Orquestração

O fluxo pode ser orquestrado no Databricks Workflows com 3 tasks encadeados:

1. Bronze
2. Silver
3. Gold

Agendamento recomendado: diariamente às 6h.

## Tecnologias

- PySpark
- SQL
- Delta Lake
- Unity Catalog
- Databricks Workflows
- Python (pandas/faker para geração dos dados fictícios)

## Estrutura do projeto

```text
meet-acai-lakehouse/
├── gerar_dados.py          # gera produtos.csv, lojas.csv e vendas.csv
├── dados/                  # arquivos CSV gerados
├── README.md               # documentação do projeto
└── .gitignore              # arquivos locais e temporários
```

## Como reproduzir

1. Instale as dependências:
   ```bash
   python -m pip install pandas faker
   ```
2. Gere os arquivos fictícios:
   ```bash
   python gerar_dados.py
   ```
3. Suba os CSVs gerados para um Volume no Databricks.
4. Importe os notebooks do pipeline no workspace do Databricks.
5. Execute o workflow com os 3 tasks encadeados.

## Observação

Os dados em `dados/vendas.csv` foram intencionalmente preparados com problemas de qualidade para praticar limpeza e transformação no Databricks.
