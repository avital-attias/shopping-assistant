/* =====================================================================
   03_test_queries.sql
   Sanity checks for the catalog. Run in SSMS after 01 + 02.
   These are the same kinds of questions the AI assistant will answer —
   the backend "tools" will run queries very similar to these.
   ===================================================================== */

USE ShopDb;
GO

/* 1) The example from the assignment:
      "אני מחפשת נעלי ספורט במידה 38 עד 300 ש"ח"
      Expected: exactly 2 rows — נעל אימון פלקס ג'וניור (229), נעל ריצה ג'וניור (249) */
SELECT  p.Id, p.Name, p.Brand, p.Color, p.Price, p.SalePrice, p.FinalPrice, ps.Size, ps.Stock
FROM    dbo.Products p
JOIN    dbo.Categories c    ON c.Id = p.CategoryId
JOIN    dbo.ProductSizes ps ON ps.ProductId = p.Id
WHERE   c.Code        = 'shoes'
  AND   p.SubCategory = N'נעלי ספורט'
  AND   ps.Size       = N'38'
  AND   ps.Stock      > 0
  AND   p.FinalPrice <= 300
ORDER BY p.FinalPrice;

/* 2) Why the other sport shoes did NOT match (useful to explain the logic) */
SELECT  p.Id, p.Name, p.FinalPrice,
        ISNULL(ps.Stock, -1) AS StockInSize38,   -- -1 = size 38 doesn't exist
        CASE
            WHEN p.FinalPrice > 300           THEN N'מעל התקציב'
            WHEN ps.Size IS NULL              THEN N'אין מידה 38'
            WHEN ps.Stock = 0                 THEN N'מידה 38 אזלה'
            ELSE N'מתאים'
        END AS Reason
FROM    dbo.Products p
LEFT JOIN dbo.ProductSizes ps ON ps.ProductId = p.Id AND ps.Size = N'38'
WHERE   p.SubCategory = N'נעלי ספורט'
ORDER BY p.Id;

/* 3) Everything on sale, biggest discount first (for the "מבצעים" page) */
SELECT  c.Name AS Category, p.Name, p.Price, p.SalePrice,
        CAST(100.0 * (p.Price - p.SalePrice) / p.Price AS DECIMAL(5,0)) AS DiscountPct
FROM    dbo.Products p
JOIN    dbo.Categories c ON c.Id = p.CategoryId
WHERE   p.SalePrice IS NOT NULL
ORDER BY DiscountPct DESC;

/* 4) Baby items in size 6-12M that are in stock, up to 100 ש"ח */
SELECT  p.Name, p.FinalPrice, ps.Size, ps.Stock
FROM    dbo.Products p
JOIN    dbo.Categories c    ON c.Id = p.CategoryId
JOIN    dbo.ProductSizes ps ON ps.ProductId = p.Id
WHERE   c.Code = 'babies' AND ps.Size = N'6-12M' AND ps.Stock > 0 AND p.FinalPrice <= 100
ORDER BY p.FinalPrice;

/* 5) A search that should return NOTHING (assistant must say so honestly):
      boots in size 40 (kids shoes go up to size 38) */
SELECT  p.Name, ps.Size, ps.Stock
FROM    dbo.Products p
JOIN    dbo.ProductSizes ps ON ps.ProductId = p.Id
WHERE   p.SubCategory = N'מגפיים' AND ps.Size = N'40' AND ps.Stock > 0;
