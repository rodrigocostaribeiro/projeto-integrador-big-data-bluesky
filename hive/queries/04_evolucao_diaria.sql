SELECT
    SUBSTR(created_at, 1, 10) AS data_publicacao,
    COUNT(*) AS total_publicacoes
FROM silver_posts_hdfs
WHERE created_at IS NOT NULL
GROUP BY SUBSTR(created_at, 1, 10)
ORDER BY data_publicacao;
