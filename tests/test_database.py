from sqlalchemy import text
from database.connection import engine


def test_insert_bronze_post():
    with engine.begin() as connection:
        connection.execute(
            text("""
                INSERT INTO bronze_posts (
                    source,
                    source_record_id,
                    batch_id,
                    raw_data
                )
                VALUES (
                    'synthetic',
                    'teste-001',
                    'lote-teste',
                    '{"texto": "Primeira publicação de teste"}'
                )
            """)
        )

    with engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT source, source_record_id, raw_data
                FROM bronze_posts
                WHERE source_record_id = 'teste-001'
            """)
        )

        post = result.fetchone()

    assert post is not None
    assert post.source == "synthetic"

    print("Registro inserido e consultado com sucesso!")
    print(post)