from pathlib import Path

import pandas as pd

from database.hive_connection import get_hive_connection


BASE_DIR = Path(__file__).resolve().parents[1]

CONSULTAS = {
    "idiomas": "01_publicacoes_por_idioma.sql",
    "categorias": "02_categorias_mais_mencionadas.sql",
    "sentimentos": "03_distribuicao_sentimentos.sql",
    "evolucao": "04_evolucao_diaria.sql",
    "palavras_chave": "05_palavras_chave_joias.sql",
}


def executar_consulta_hive(nome_arquivo):
    caminho = BASE_DIR / "hive" / "queries" / nome_arquivo

    if not caminho.exists():
        raise FileNotFoundError(
            f"Consulta HiveQL não encontrada: {caminho}"
        )

    sql = caminho.read_text(encoding="utf-8").strip().removesuffix(";")

    conexao = get_hive_connection()

    try:
        cursor = conexao.cursor()
        cursor.execute(sql)

        colunas = [coluna[0] for coluna in cursor.description]
        registros = cursor.fetchall()

        return pd.DataFrame(registros, columns=colunas)

    finally:
        cursor.close()
        conexao.close()


def carregar_analises_hive():
    resultados = {}

    for nome, arquivo in CONSULTAS.items():
        resultados[nome] = executar_consulta_hive(arquivo)

    return resultados


if __name__ == "__main__":
    analises = carregar_analises_hive()

    for nome, dataframe in analises.items():
        print(f"\n===== {nome.upper()} =====")
        print(dataframe.to_string(index=False))
