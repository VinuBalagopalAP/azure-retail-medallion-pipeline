-- Expected: products 10, stores 5, transactions 30
SELECT 'products' AS table_name, COUNT(*) AS row_count FROM products
UNION ALL SELECT 'stores', COUNT(*) FROM stores
UNION ALL SELECT 'transactions', COUNT(*) FROM transactions;
