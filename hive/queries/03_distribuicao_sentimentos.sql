SELECT
    COALESCE(sentiment, 'nao_classificado') AS sentimento,
    COUNT(*) AS total_publicacoes
FROM silver_posts_hdfs
GROUP BY COALESCE(sentiment, 'nao_classificado')
ORDER BY total_publicacoes DESC;
