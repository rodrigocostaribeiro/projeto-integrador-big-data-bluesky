SELECT
    language,
    COUNT(*) AS total_publicacoes
FROM silver_posts_hdfs
GROUP BY language
ORDER BY total_publicacoes DESC;
