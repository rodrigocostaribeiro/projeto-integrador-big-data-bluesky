SELECT 'joias' AS palavra_chave, COUNT(DISTINCT id) AS publicacoes
FROM silver_posts_hdfs
WHERE LOWER(post_text) RLIKE 'jewel|jewelry|jewellery|joia|joias'

UNION ALL

SELECT 'ouro', COUNT(DISTINCT id)
FROM silver_posts_hdfs
WHERE LOWER(post_text) RLIKE 'gold|ouro'

UNION ALL

SELECT 'prata', COUNT(DISTINCT id)
FROM silver_posts_hdfs
WHERE LOWER(post_text) RLIKE 'silver|prata'

UNION ALL

SELECT 'brincos', COUNT(DISTINCT id)
FROM silver_posts_hdfs
WHERE LOWER(post_text) RLIKE 'earring|brinco'

UNION ALL

SELECT 'colares', COUNT(DISTINCT id)
FROM silver_posts_hdfs
WHERE LOWER(post_text) RLIKE 'necklace|colar'

UNION ALL

SELECT 'pulseiras', COUNT(DISTINCT id)
FROM silver_posts_hdfs
WHERE LOWER(post_text) RLIKE 'bracelet|pulseira';
