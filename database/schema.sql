
-- ============================================
-- PROJETO INTEGRADOR - BLUESKY JOIAS
-- Estrutura inicial: Bronze, Silver e Gold
-- PostgreSQL 17
-- ============================================

-- CAMADA BRONZE: dados brutos
CREATE TABLE IF NOT EXISTS bronze_posts (
    id BIGSERIAL PRIMARY KEY,
    source VARCHAR(50) NOT NULL,
    source_record_id TEXT,
    collected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    batch_id VARCHAR(100),
    raw_data JSONB NOT NULL,
    processing_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    rejection_reason TEXT
);

-- CAMADA SILVER: dados tratados
CREATE TABLE IF NOT EXISTS silver_posts (
    id BIGSERIAL PRIMARY KEY,
    bronze_id BIGINT REFERENCES bronze_posts(id),
    post_uri TEXT NOT NULL UNIQUE,
    author_pseudonym VARCHAR(128),
    post_text TEXT NOT NULL,
    created_at TIMESTAMPTZ,
    collected_at TIMESTAMPTZ NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    language VARCHAR(20),
    category VARCHAR(100),
    sentiment VARCHAR(20),
    quality_status VARCHAR(20) NOT NULL DEFAULT 'valid',
    source VARCHAR(50) NOT NULL,
    batch_id VARCHAR(100),

    CONSTRAINT valid_sentiment
        CHECK (sentiment IS NULL OR sentiment IN
        ('positive', 'neutral', 'negative'))
);

-- CAMADA GOLD: indicadores agregados
CREATE TABLE IF NOT EXISTS gold_trends (
    id BIGSERIAL PRIMARY KEY,
    trend_date DATE NOT NULL,
    category VARCHAR(100) NOT NULL,
    source VARCHAR(50) NOT NULL,
    total_mentions INTEGER NOT NULL DEFAULT 0,
    positive_mentions INTEGER NOT NULL DEFAULT 0,
    neutral_mentions INTEGER NOT NULL DEFAULT 0,
    negative_mentions INTEGER NOT NULL DEFAULT 0,
    generated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    batch_id VARCHAR(100),

    CONSTRAINT unique_daily_trend
        UNIQUE (trend_date, category, source),

    CONSTRAINT valid_mention_counts
        CHECK (
            total_mentions >= 0
            AND positive_mentions >= 0
            AND neutral_mentions >= 0
            AND negative_mentions >= 0
        )
);

-- ÍNDICES PARA MELHORAR AS CONSULTAS
CREATE INDEX IF NOT EXISTS idx_bronze_collected
    ON bronze_posts (collected_at);

CREATE INDEX IF NOT EXISTS idx_bronze_batch
    ON bronze_posts (batch_id);

CREATE INDEX IF NOT EXISTS idx_silver_created
    ON silver_posts (created_at);

CREATE INDEX IF NOT EXISTS idx_silver_category
    ON silver_posts (category);

CREATE INDEX IF NOT EXISTS idx_silver_source
    ON silver_posts (source);

CREATE INDEX IF NOT EXISTS idx_gold_date
    ON gold_trends (trend_date);

-- FIM DA ESTRUTURA
