
import streamlit as st
import pandas as pd
import plotly.express as px

from sqlalchemy import text
from database.connection import engine


# ==========================================
# CONFIGURAÇÃO DA PÁGINA
# ==========================================

st.set_page_config(
    page_title="Inteligência de Mercado | Renata Ribeiro Joias",
    page_icon="💎",
    layout="wide"
)

# ==========================================
# ESTILO VISUAL
# ==========================================

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    [data-testid="stMetric"] {
        background-color: rgba(128, 128, 128, 0.08);
        padding: 18px;
        border-radius: 12px;
    }

    h1, h2, h3 {
        letter-spacing: -0.5px;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# CABEÇALHO
# ==========================================

st.title("💎 Inteligência de Mercado")
st.subheader("Renata Ribeiro Joias")

st.caption(
    "Monitoramento exploratório de publicações públicas do Bluesky"
)

st.divider()


# ==========================================
# CONSULTAS AO POSTGRESQL
# ==========================================

@st.cache_data(ttl=60)
def carregar_dados():

    consulta_silver = text("""
        SELECT
            id,
            post_text,
            created_at,
            language,
            category,
            source
        FROM silver_posts
        ORDER BY created_at DESC
    """)

    consulta_gold = text("""
        SELECT
            trend_date,
            category,
            total_mentions
        FROM gold_trends
        ORDER BY trend_date
    """)

    with engine.connect() as conexao:
        silver = pd.read_sql(consulta_silver, conexao)
        gold = pd.read_sql(consulta_gold, conexao)

    return silver, gold


try:
    df, gold = carregar_dados()

except Exception as erro:
    st.error(f"Erro ao consultar o PostgreSQL: {erro}")
    st.stop()


# ==========================================
# INDICADORES PRINCIPAIS
# ==========================================

total_publicacoes = len(df)

total_mencoes = int(gold["total_mentions"].sum()) if not gold.empty else 0

total_categorias = (
    df["category"]
    .dropna()
    .str.split(",")
    .explode()
    .str.strip()
    .nunique()
    if not df.empty else 0
)

total_idiomas = (
    df["language"].nunique()
    if not df.empty else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Publicações analisadas",
    total_publicacoes
)

col2.metric(
    "Menções categorizadas",
    total_mencoes
)

col3.metric(
    "Categorias identificadas",
    total_categorias
)

col4.metric(
    "Idiomas identificados",
    total_idiomas
)


st.divider()


# ==========================================
# GRÁFICOS
# ==========================================

coluna_esquerda, coluna_direita = st.columns(2)

with coluna_esquerda:

    st.subheader("Menções por categoria")

    if not gold.empty:

        categorias = (
            gold.groupby("category", as_index=False)
            ["total_mentions"].sum()
            .sort_values("total_mentions", ascending=False)
        )

        fig = px.bar(
            categorias,
            x="category",
            y="total_mentions",
            labels={
                "category": "Categoria",
                "total_mentions": "Menções"
            }
        )

        fig.update_layout(
            template="plotly_white",
            showlegend=False,
            margin=dict(t=20, b=20)
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Ainda não existem indicadores na camada Gold.")


with coluna_direita:

    st.subheader("Distribuição por idioma")

    if not df.empty:

        idiomas = (
            df["language"]
            .value_counts()
            .reset_index()
        )

        idiomas.columns = ["Idioma", "Quantidade"]

        nomes_idiomas = {
            "pt": "Português",
            "en": "Inglês",
            "es": "Espanhol"
        }

        idiomas["Idioma"] = idiomas["Idioma"].map(
            lambda x: nomes_idiomas.get(x, x)
        )

        fig = px.pie(
            idiomas,
            names="Idioma",
            values="Quantidade",
            hole=0.55
        )

        fig.update_layout(
            template="plotly_white",
            margin=dict(t=20, b=20)
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Ainda não existem publicações na Silver.")


st.divider()


# ==========================================
# EVOLUÇÃO DAS MENÇÕES
# ==========================================

st.subheader("Evolução das menções ao longo do tempo")

if not gold.empty:

    evolucao = (
        gold.groupby("trend_date", as_index=False)
        ["total_mentions"].sum()
    )

    fig = px.line(
        evolucao,
        x="trend_date",
        y="total_mentions",
        markers=True,
        labels={
            "trend_date": "Data",
            "total_mentions": "Menções"
        }
    )

    fig.update_layout(
        template="plotly_white",
        margin=dict(t=20, b=20)
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("A evolução aparecerá após a consolidação dos dados.")


st.divider()


# ==========================================
# PUBLICAÇÕES COLETADAS
# ==========================================

st.subheader("Publicações identificadas")

if not df.empty:

    filtro_idioma = st.selectbox(
        "Filtrar por idioma",
        ["Todos"] + sorted(df["language"].dropna().unique().tolist())
    )

    df_exibicao = df.copy()

    if filtro_idioma != "Todos":
        df_exibicao = df_exibicao[
            df_exibicao["language"] == filtro_idioma
        ]

    st.dataframe(
        df_exibicao[
            ["created_at", "language", "category", "post_text"]
        ],
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("Nenhuma publicação disponível para exibição.")


# ==========================================
# RODAPÉ
# ==========================================

st.divider()

st.caption(
    "Projeto Integrador | Big Data e Inteligência Artificial | "
    "Análise exploratória de dados públicos do Bluesky"
)

if st.button("🔄 Atualizar painel"):
    st.cache_data.clear()
    st.rerun()


# ==========================================
# ANALISES COM APACHE HIVE
# ==========================================

from database.hive_analytics import carregar_analises_hive


st.divider()
st.header("Análises com Apache Hive")
st.caption(
    "Indicadores analíticos processados pelo Apache Hive "
    "a partir dos dados armazenados no HDFS."
)


@st.cache_data(ttl=300)
def carregar_resultados_hive():
    return carregar_analises_hive()


try:
    analises = carregar_resultados_hive()

    # PRIMEIRA LINHA: IDIOMAS E CATEGORIAS
    coluna1, coluna2 = st.columns(2)

    with coluna1:
        st.subheader("Publicações por idioma")

        idiomas = analises["idiomas"]

        nomes_idiomas = {
            "pt": "Português",
            "en": "Inglês",
            "es": "Espanhol"
        }

        idiomas["language"] = idiomas["language"].map(
            lambda x: nomes_idiomas.get(x, x)
        )

        fig_idiomas = px.pie(
            idiomas,
            names="language",
            values="total_publicacoes",
            hole=0.5
        )

        st.plotly_chart(
            fig_idiomas,
            use_container_width=True
        )

    with coluna2:
        st.subheader("Categorias mais mencionadas")

        categorias_hive = analises["categorias"].sort_values(
            "total_mencoes",
            ascending=True
        )

        fig_categorias = px.bar(
            categorias_hive,
            x="total_mencoes",
            y="categoria",
            orientation="h",
            labels={
                "categoria": "Categoria",
                "total_mencoes": "Menções"
            }
        )

        st.plotly_chart(
            fig_categorias,
            use_container_width=True
        )

    # SEGUNDA LINHA: SENTIMENTOS E EVOLUÇÃO
    coluna3, coluna4 = st.columns(2)

    with coluna3:
        st.subheader("Distribuição de sentimentos")

        sentimentos = analises["sentimentos"]

        fig_sentimentos = px.bar(
            sentimentos,
            x="sentimento",
            y="total_publicacoes",
            labels={
                "sentimento": "Classificação",
                "total_publicacoes": "Publicações"
            }
        )

        st.plotly_chart(
            fig_sentimentos,
            use_container_width=True
        )

        st.caption(
            "A classificação de sentimentos ainda não foi implementada. "
            "Os registros atuais estão como não classificados."
        )

    with coluna4:
        st.subheader("Evolução diária das publicações")

        evolucao_hive = analises["evolucao"].copy()

        evolucao_hive["data_publicacao"] = pd.to_datetime(
            evolucao_hive["data_publicacao"]
        )

        fig_evolucao = px.line(
            evolucao_hive,
            x="data_publicacao",
            y="total_publicacoes",
            markers=True,
            labels={
                "data_publicacao": "Data",
                "total_publicacoes": "Publicações"
            }
        )

        st.plotly_chart(
            fig_evolucao,
            use_container_width=True
        )

    # TERCEIRA LINHA: PALAVRAS-CHAVE
    st.subheader("Palavras-chave relacionadas a joias")

    palavras = analises["palavras_chave"].sort_values(
        "publicacoes",
        ascending=True
    )

    fig_palavras = px.bar(
        palavras,
        x="publicacoes",
        y="palavra_chave",
        orientation="h",
        labels={
            "palavra_chave": "Palavra-chave",
            "publicacoes": "Publicações"
        }
    )

    st.plotly_chart(
        fig_palavras,
        use_container_width=True
    )

    st.caption(
        "As contagens de palavras-chave podem se sobrepor, "
        "pois uma publicação pode conter vários termos."
    )

except Exception as erro:
    st.error(
        f"Não foi possível carregar as análises do Hive: {erro}"
    )
