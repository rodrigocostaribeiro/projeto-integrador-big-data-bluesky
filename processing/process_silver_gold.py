
from sqlalchemy import text
from database.connection import engine


def processar_silver_gold():

    comando = text("""
        WITH categorias AS (
            SELECT
                created_at::date AS trend_date,
                TRIM(categoria) AS category,
                source,
                sentiment,
                batch_id
            FROM silver_posts
            CROSS JOIN LATERAL
                UNNEST(STRING_TO_ARRAY(category, ',')) AS categoria
            WHERE created_at IS NOT NULL
              AND category IS NOT NULL
        )

        INSERT INTO gold_trends (
            trend_date,
            category,
            source,
            total_mentions,
            positive_mentions,
            neutral_mentions,
            negative_mentions,
            batch_id
        )

        SELECT
            trend_date,
            category,
            source,
            COUNT(*),
            COUNT(*) FILTER (WHERE sentiment = 'positive'),
            COUNT(*) FILTER (WHERE sentiment = 'neutral'),
            COUNT(*) FILTER (WHERE sentiment = 'negative'),
            MAX(batch_id)

        FROM categorias

        GROUP BY trend_date, category, source

        ON CONFLICT (trend_date, category, source)
        DO UPDATE SET
            total_mentions = EXCLUDED.total_mentions,
            positive_mentions = EXCLUDED.positive_mentions,
            neutral_mentions = EXCLUDED.neutral_mentions,
            negative_mentions = EXCLUDED.negative_mentions,
            generated_at = NOW(),
            batch_id = EXCLUDED.batch_id;
    """)

    with engine.begin() as conexao:
        resultado = conexao.execute(comando)

    print("===== PROCESSAMENTO SILVER → GOLD =====")
    print("Indicadores consolidados com sucesso!")
    print(f"Linhas inseridas ou atualizadas: {resultado.rowcount}")


if __name__ == "__main__":
    processar_silver_gold()
