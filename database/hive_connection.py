import os
from dotenv import load_dotenv
from pyhive import hive

load_dotenv()


def get_hive_connection():
    return hive.Connection(
        host=os.getenv("HIVE_HOST", "localhost"),
        port=int(os.getenv("HIVE_PORT", "10000")),
        username=os.getenv("HIVE_USER", "hive"),
        database=os.getenv("HIVE_DATABASE", "default"),
        auth="NONE"
    )


def test_hive_connection():
    conexao = get_hive_connection()

    try:
        cursor = conexao.cursor()
        cursor.execute("SELECT COUNT(*) FROM silver_posts_hdfs")
        total = cursor.fetchone()[0]

        print("Conexão com Hive estabelecida!")
        print(f"Publicações disponíveis: {total}")

        cursor.close()

    finally:
        conexao.close()


if __name__ == "__main__":
    test_hive_connection()
