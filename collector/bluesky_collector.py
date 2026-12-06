from uuid import uuid4
from sqlalchemy import text
from database.connection import engine
import re
import asyncio
import json
from collections import Counter

import websockets
from langdetect import detect, LangDetectException

JETSTREAM_URL = (
    "wss://jetstream.us-east.bsky.network"
    "/xrpc/network.bsky.jetstream.subscribeEvents"
    "?collections=app.bsky.feed.post&kinds=commit"
)

BATCH_ID = str(uuid4())
IDIOMAS_PERMITIDOS = {"pt", "en", "es"}

# Termos que indicam claramente o universo das joias
TERMOS_JOIAS = [
    "joia", "joias", "jóia", "jóias",
    "jewelry", "jewellery",
    "joya", "joyas",
    "semijoia", "semijoias", "semijoyas",
    "demi-fine jewelry",
    "necklace", "necklaces",
    "earring", "earrings",
    "bracelet", "bracelets",
    "anklet", "anklets",
    "colar", "colares",
    "brinco", "brincos",
    "pulseira", "pulseiras",
    "pendant", "pendants",
    "pulsera", "pulseras",
    "ankle ring"
]

TERMOS_EXCLUSAO = [
    "wristwatch",
    "watch strap",
    "watch band",
    "relógio de pulso",
    "pulseira de relógio",
    "silicone wristband",
    "wristbands",
    "advent calendar",
    "roleplay",
    "roleplay scene",
    "pendant light",
    "pendant lighting",
    "ceiling light",
    "chandelier",
    "living room lighting",
    "dining room lighting",
    "vanguards game",
    "zelda",
    "ocarina of time",
    "booksky",
    "apple books",
    "fictional character",
    "cosplay jewelry"
]

# Termos que ajudam a confirmar o contexto de uma joia
TERMOS_CONTEXTO = [
    "diamond", "diamonds",
    "gemstone", "gemstones",
    "carat", "karat",
    "wedding ring",
    "14k", "18k", "24k",
    "925", "sterling",
    "prong", "setting",
    "gold jewelry", "silver jewelry",
    "ouro 18k", "prata 925",
    "oro 18k", "plata 925"
]

CATEGORIAS = {
    "joias": [
        "joia", "joias", "jóia", "jóias",
        "jewelry", "jewellery", "joya", "joyas"
    ],
    "semijoias": [
        "semijoia", "semijoias",
        "demi-fine jewelry", "semijoyas"
    ],
    "ouro": [
        "ouro", "gold", "oro"
    ],
    "prata": [
        "prata", "silver", "plata"
    ],
    "colares": [
        "colar", "colares", "necklace", "necklaces",
        "collar", "collares"
    ],
    "brincos": [
        "brinco", "brincos", "earring", "earrings",
        "pendiente", "pendientes"
    ],
    "pulseiras": [
        "pulseira", "pulseiras", "bracelet",
        "bracelets", "pulsera", "pulseras"
    ],
    "aneis": [
        "anel", "aneis", "anéis", "ring", "rings",
        "anillo", "anillos", "ankle ring"
    ],
    "acessorios": [
        "acessorio", "acessorios",
        "accessory", "accessories",
        "accesorio", "accesorios"
    ],
    "tendencias": [
        "tendencia", "tendencias",
        "trend", "trends",
        "tendência", "tendências"
    ]
}

def identificar_idioma(texto):
    try:
        return detect(texto)
    except LangDetectException:
        return "indeterminado"

def contem_termo(texto, termos):
    for termo in termos:
        padrao = (
            r"(?<!\w)"
            + re.escape(termo.lower())
            + r"(?!\w)"
        )

        if re.search(padrao, texto):
            return True

    return False

def salvar_publicacao_bronze(evento, batch_id):
    commit = evento.get("commit") or evento.get("payload", {})

    did = evento.get("did", "")
    collection = commit.get("collection", "app.bsky.feed.post")
    rkey = commit.get("rkey", "")

    source_record_id = f"{did}/{collection}/{rkey}"

    comando = text("""
        INSERT INTO bronze_posts (
            source,
            source_record_id,
            batch_id,
            raw_data
        )
        VALUES (
            :source,
            :source_record_id,
            :batch_id,
            CAST(:raw_data AS JSONB)
        )
        RETURNING id
    """)

    with engine.begin() as conexao:
        resultado = conexao.execute(
            comando,
            {
                "source": "bluesky",
                "source_record_id": source_record_id,
                "batch_id": batch_id,
                "raw_data": json.dumps(evento, ensure_ascii=False)
            }
        )

        return resultado.scalar_one()

def classificar_publicacao(texto):
    texto_lower = texto.lower()

    # 1. Excluir notícias e conteúdos fora do objetivo comercial
    termos_noticias = [
        "stealing jewelry",
        "stolen jewelry",
        "jewelry theft",
        "theft of jewelry",
        "stealing silver bars",
        "roubo de joias",
        "furto de joias",
        "roubo de prata",
        "assalto a joalheria"
    ]

    if contem_termo(texto_lower, TERMOS_EXCLUSAO):
        return []

    if contem_termo(texto_lower, termos_noticias):
        return []

    # 2. Identificar produtos complementares
    termos_complementares = [
        "jewelry organizer",
        "jewelry storage",
        "jewelry box",
        "jewelry tray",
        "jewelry display",
        "jewelry dish",
        "organizador de joias",
        "organizador de bijuterias",
        "caixa de joias",
        "porta-joias",
        "expositor de joias",
        "bandeja de armazenamento de joias",
        "jewelry ring box",
        "ring box",
        "ring holder",
        "ring storage",
        "porta-anel",
        "porta-alianças",
        "caixa para anel",
    ]

    if contem_termo(texto_lower, termos_complementares):
        return ["complementares"]

    # 3. Exigir pelo menos um termo relacionado a joias
    if not contem_termo(texto_lower, TERMOS_JOIAS):
        return []

    # 4. Identificar categorias específicas
    categorias_encontradas = []

    for categoria, palavras in CATEGORIAS.items():

        if categoria == "tendencias":
            continue

        for palavra in palavras:
            padrao = (
                r"(?<!\w)"
                + re.escape(palavra.lower())
                + r"(?!\w)"
            )

            if re.search(padrao, texto_lower):
                categorias_encontradas.append(categoria)
                break

    # 5. Identificar sinais de opinião, estilo e preferência
    termos_tendencias = [
        "trend",
        "trends",
        "trending",
        "fashion trend",
        "fashion trends",
        "jewelry trends",
        "popular style",
        "in style",
        "está na moda",
        "estao na moda",
        "tendencia",
        "tendencias",
        "tendência",
        "tendências",
        "tendência de moda",
        "tendências de moda",
        "tendencia de moda",
        "tendencias de moda",
        "estilo em alta",
        "mais procurados"
]

    # 6. Determinar o grupo principal
    if contem_termo(texto_lower, termos_tendencias):
        grupo = "tendencias"
    else:
        grupo = "produtos"

    # 7. Montar resultado sem duplicar categorias
    resultado = [grupo]

    for categoria in categorias_encontradas:
        if categoria not in resultado:
            resultado.append(categoria)

    return resultado

async def collect_posts():
    total = 0
    aceitas = 0

    contador_idiomas = Counter()
    contador_categorias = Counter()

    while True:
        try:
            print("\nConectando ao Bluesky Jetstream...")

            async with websockets.connect(
                JETSTREAM_URL,
                ping_interval=30,
                ping_timeout=60,
                close_timeout=10
            ) as websocket:

                print("Conectado!")
                print("Monitorando joias em português, inglês e espanhol...\n")

                async for message in websocket:
                    event = json.loads(message)

                    # Compatibilidade com os formatos de evento
                    commit = event.get("commit") or event.get("payload", {})

                    if not isinstance(commit, dict):
                        continue

                    if commit.get("operation") != "create":
                        continue

                    record = commit.get("record", {})
                    texto = record.get("text", "").strip()

                    if len(texto) < 20:
                        continue

                    total += 1

                    idioma = identificar_idioma(texto)
                    contador_idiomas[idioma] += 1

                    if idioma not in IDIOMAS_PERMITIDOS:
                        continue

                    categorias = classificar_publicacao(texto)

                    if not categorias:
                        continue

                    # Salvar publicação aprovada na camada Bronze
                    try:
                        bronze_id = salvar_publicacao_bronze(event, BATCH_ID)
                        print(f"GRAVADO NO POSTGRESQL! ID: {bronze_id}")
                    except Exception as erro:
                        print(f"\nErro ao salvar no PostgreSQL: {erro}")
                        continue

                    aceitas += 1

                    for categoria in categorias:
                        contador_categorias[categoria] += 1

                    print("\n" + "=" * 60)
                    print(f"Publicação relevante: {aceitas}")
                    print(f"Analisadas: {total}")
                    print(f"Idioma: {idioma}")
                    print(f"Categorias: {', '.join(categorias)}")
                    print(f"Data: {record.get('createdAt')}")
                    print(f"ID Bronze no PostgreSQL: {bronze_id}")
                    print(f"Texto: {texto[:400]}")
                    print("=" * 60)

                    if aceitas % 10 == 0:
                        print("\n--- RESUMO DA COLETA ---")
                        print(f"Analisadas: {total}")
                        print(f"Relevantes e salvas: {aceitas}")
                        print("Idiomas:", contador_idiomas.most_common())
                        print("Categorias:", contador_categorias.most_common())

        except asyncio.CancelledError:
            print("\nColeta cancelada.")
            raise

        except Exception as erro:
            print(f"\nConexão interrompida: {erro}")
            print("Nova tentativa em 5 segundos...")

            await asyncio.sleep(5)

if __name__ == "__main__":
    try:
        asyncio.run(collect_posts())
    except KeyboardInterrupt:
        print("\nColeta interrompida pelo usuário.")
    except Exception as error:
        print(f"Erro na coleta: {error}")
