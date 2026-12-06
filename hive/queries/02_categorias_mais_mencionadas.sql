SELECT
    TRIM(categoria) AS categoria,
    COUNT(*) AS total_mencoes
FROM silver_posts_hdfs
LATERAL VIEW EXPLODE(SPLIT(category, ',')) categorias AS categoria
GROUP BY TRIM(categoria)
ORDER BY total_mencoes DESC;
