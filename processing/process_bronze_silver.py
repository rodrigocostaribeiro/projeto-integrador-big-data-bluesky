
import json

from sqlalchemy import text

from database.connection import engine
from collector.bluesky_collector import (
    classificar_publicacao,
    identificar_idioma,
    IDIOMAS_PERMITIDOS
)


def processar_bronze_silver():

    processados = 0
    rejeitados = 0

    consulta = text("""
        SELECT
            id,
            raw_data,
            collected_at,
            batch_id
        FROM bronze_posts
        WHERE source = 'bluesky'
          AND processing_status = 'pending'
        ORDER BY id
    """)

    with engine.begin() as conexao:

        registros = conexao.execute(consulta).mappings().all()

        print(f"Registros encontrados na Bronze: {len(registros)}")

        for registro in registros:

            bronze_id = registro["id"]
            evento = registro["raw_data"]

            if isinstance(evento, str):
                evento = json.loads(evento)

            payload = evento.get("payload") or evento.get("commit") or {}

            record = payload.get("record", {})
            texto = record.get("text", "").strip()

            # Validar o conteúdo
            if not texto:
                rejeitados += 1

                conexao.execute(
                    text("""
                        UPDATE bronze_posts
                        SET processing_status = 'rejected',
                            rejection_reason = 'Publicação sem texto'
                        WHERE id = :id
                    """),
                    {"id": bronze_id}
                )
                continue

            # Identificar idioma
            idioma = identificar_idioma(texto)

            if idioma not in IDIOMAS_PERMITIDOS:
                rejeitados += 1

                conexao.execute(
                    text("""
                        UPDATE bronze_posts
                        SET processing_status = 'rejected',
                            rejection_reason = 'Idioma não permitido'
                        WHERE id = :id
                    """),
                    {"id": bronze_id}
                )
                continue

            # Classificar publicação
            categorias = classificar_publicacao(texto)

            if not categorias:
                rejeitados += 1

                conexao.execute(
                    text("""
                        UPDATE bronze_posts
                        SET processing_status = 'rejected',
                            rejection_reason = 'Publicação não relevante'
                        WHERE id = :id
                    """),
                    {"id": bronze_id}
                )
                continue

            # Criar identificador interno único
            post_uri = f"bluesky://bronze/{bronze_id}"

            # Extrair data original
            data_publicacao = record.get("createdAt")

            # Inserir na camada Silver
            conexao.execute(
                text("""
                    INSERT INTO silver_posts (
                        bronze_id,
                        post_uri,
                        author_pseudonym,
                        post_text,
                        created_at,
                        collected_at,
                        language,
                        category,
                        source,
                        batch_id
                    )
                    VALUES (
                        :bronze_id,
                        :post_uri,
                        NULL,
                        :post_text,
                        CAST(:created_at AS TIMESTAMPTZ),
                        :collected_at,
                        :language,
                        :category,
                        'bluesky',
                        :batch_id
                    )
                    ON CONFLICT (post_uri) DO NOTHING
                """),
                {
                    "bronze_id": bronze_id,
                    "post_uri": post_uri,
                    "post_text": texto,
                    "created_at": data_publicacao,
                    "collected_at": registro["collected_at"],
                    "language": idioma,
                    "category": ", ".join(categorias),
                    "batch_id": registro["batch_id"]
                }
            )

            # Atualizar status na Bronze
            conexao.execute(
                text("""
                    UPDATE bronze_posts
                    SET processing_status = 'processed'
                    WHERE id = :id
                """),
                {"id": bronze_id}
            )

            processados += 1

    print("\n===== PROCESSAMENTO BRONZE → SILVER =====")
    print(f"Publicações processadas: {processados}")
    print(f"Publicações rejeitadas: {rejeitados}")
    print("Processamento finalizado!")


if __name__ == "__main__":
    processar_bronze_silver()
