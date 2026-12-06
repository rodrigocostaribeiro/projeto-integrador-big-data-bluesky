# Projeto Integrador – Bluesky e Big Data

## Sobre o projeto

Este projeto foi desenvolvido para a disciplina de Big Data e Inteligência Artificial da PUC Goiás.

A proposta é coletar publicações públicas da rede social Bluesky relacionadas ao mercado de joias, utilizando como referência a empresa Renata Ribeiro Joias, localizada em Goiânia.

O objetivo é analisar essas publicações e identificar assuntos, produtos e tendências que possam gerar informações úteis para a empresa.

## Tecnologias utilizadas

- Python
- Bluesky Jetstream
- PostgreSQL
- Apache Hadoop (HDFS)
- Apache Hive
- Streamlit
- Docker

## Como funciona o projeto

O funcionamento está dividido em algumas etapas:

1. Coleta de publicações públicas do Bluesky.
2. Armazenamento dos dados no PostgreSQL.
3. Limpeza e organização das publicações.
4. Envio dos dados tratados para o Hadoop (HDFS).
5. Análise dos dados utilizando consultas HiveQL.
6. Apresentação dos resultados em um dashboard.

O projeto utiliza três etapas de organização dos dados: Bronze, Silver e Gold.

## Estrutura das pastas

```text
projeto-bluesky-joias/
├── collector/       # Coleta de publicações
├── dashboard/       # Dashboard Streamlit
├── database/        # Conexões e estrutura do banco
├── hadoop/          # Configurações do Hadoop
├── hive/            # Configurações e consultas SQL
├── processing/      # Tratamento dos dados
├── tests/           # Testes
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Como executar

### 1. Criar o ambiente Python

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instalar as dependências:

```bash
pip install -r requirements.txt
```

### 2. Configurar o banco de dados

Copiar o arquivo de exemplo:

```bash
cp .env.example .env
```

Depois, editar o `.env` e preencher as configurações do PostgreSQL.

### 3. Iniciar os serviços

Com o Docker instalado, executar:

```bash
docker compose up -d
```

Verificar se os serviços estão funcionando:

```bash
docker compose ps
```

### 4. Executar a coleta

```bash
python -m collector.bluesky_collector
```

A coleta permanece ativa até ser interrompida com `Ctrl + C`.

### 5. Processar os dados

Primeiro, executar:

```bash
python -m processing.process_bronze_silver
```

Depois:

```bash
python -m processing.process_silver_gold
```

### 6. Executar o dashboard

```bash
PYTHONPATH=. streamlit run dashboard/app.py
```

Abrir no navegador:

http://localhost:8501

## Análises realizadas com Hive

O projeto possui cinco consultas HiveQL:

1. Publicações por idioma.
2. Categorias mais mencionadas.
3. Distribuição de sentimentos.
4. Evolução diária das publicações.
5. Frequência de palavras-chave relacionadas a joias.

Os arquivos SQL estão disponíveis na pasta `hive/queries`.

## Observações

- Os dados utilizados são provenientes de publicações públicas do Bluesky.
- As categorias podem aparecer em mais de uma publicação e uma mesma publicação pode conter várias categorias.
- A análise de sentimentos ainda não está implementada. Por isso, os registros sem classificação aparecem como não classificados.
- Os dados reais coletados não fazem parte deste repositório.
- O arquivo `.env` contém informações de acesso e não deve ser compartilhado.

## Objetivo final

Demonstrar como ferramentas de Big Data podem ser utilizadas para coletar, armazenar e analisar dados de redes sociais, transformando publicações em informações que podem auxiliar na compreensão do mercado de joias.
