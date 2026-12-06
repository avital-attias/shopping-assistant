/* =====================================================================
   02_seed_data.sql
   Fills ShopDb with the KidsShop demo catalog: 3 categories, 50 products —
   kids shoes, kids clothes and baby clothes.
   Run AFTER 01_create_schema.sql. Safe to re-run (clears data first).

   How sizes are written below:
     'size:stock,size:stock,...'   e.g. '38:6,39:0'  -> size 38 has 6 units,
                                                       size 39 is out of stock
   The script splits that text into rows of dbo.ProductSizes.

   Test cases built into the data on purpose (for checking the assistant):
     * "Sport shoes, size 38, up to 300" -> exactly 2 matches (ids 1, 2).
       Id 6 (269) is under budget but size 38 is OUT OF STOCK; id 4 is on
       sale but still above 300; ids 3 and 16 don't come in size 38.
     * Genders are only בנים / בנות / יוניסקס — every product is for kids.
     * Several items have a SalePrice (for the "מבצעים" page).
     * Some sizes have stock 0 (the assistant must not offer them).
   ===================================================================== */

USE ShopDb;
GO

SET NOCOUNT ON;

-- TRUNCATE also resets the IDENTITY counter, so ProductSizes ids start at 1 on every run
-- (no table references ProductSizes, so TRUNCATE is allowed; Products/Categories are referenced, so they use DELETE)
TRUNCATE TABLE dbo.ProductSizes;
DELETE FROM dbo.Products;
DELETE FROM dbo.Categories;
GO

/* ------------------------------ Categories ------------------------------ */
INSERT INTO dbo.Categories (Id, Code, Name) VALUES
    (1, 'shoes',  N'נעלי ילדים'),
    (2, 'kids',   N'בגדי ילדים'),
    (3, 'babies', N'תינוקות');
GO

/* ------------------------------- Products -------------------------------
   Columns: Id, CategoryId, SubCategory, Name, Brand, Gender, Color,
            Price, SalePrice, Description, Sizes
   ------------------------------------------------------------------------ */
DECLARE @Seed TABLE (
    Id INT, CategoryId INT, SubCategory NVARCHAR(50), Name NVARCHAR(100),
    Brand NVARCHAR(50), Gender NVARCHAR(20), Color NVARCHAR(30),
    Price DECIMAL(10,2), SalePrice DECIMAL(10,2), Description NVARCHAR(500),
    Sizes NVARCHAR(400)
);

INSERT INTO @Seed VALUES
-- ======================== 1. נעלי ילדים (shoes) ==========================
-- Sizes = European shoe sizes for kids: 19-23 first steps, 24-30 small kids, 31-38 juniors
( 1, 1, N'נעלי ספורט',      N'נעל ריצה ג''וניור',      N'Stride', N'יוניסקס', N'לבן',    249, NULL, N'נעל ריצה קלה ונושמת עם סוליית קצף רכה, לבית הספר ולחוגי ספורט', N'31:3,32:4,33:5,34:4,35:4,36:3,37:3,38:4'),
( 2, 1, N'נעלי ספורט',      N'נעל אימון פלקס ג''וניור', N'Stride', N'יוניסקס', N'שחור',   229, NULL, N'נעל ספורט יציבה לשיעורי ספורט ולמשחקים בחצר', N'33:3,34:4,35:4,36:3,37:2,38:2'),
( 3, 1, N'נעלי ספורט',      N'נעל ספורט סקוטש',        N'Stride', N'יוניסקס', N'כחול',   169, NULL, N'נעל ספורט עם סגירת סקוטש שקל לנעול לבד', N'24:4,25:5,26:5,27:4,28:4,29:3,30:2'),
( 4, 1, N'נעלי ספורט',      N'נעל ריצה פרו ג''וניור',  N'Stride', N'יוניסקס', N'כחול',   399, 349,  N'נעל ריצה מקצועית לילדים שמתאמנים באתלטיקה', N'34:2,35:3,36:2,37:2,38:1'),
( 5, 1, N'סניקרס',          N'סניקרס אורבן קידס',      N'Urban',  N'יוניסקס', N'לבן',    229, 179,  N'סניקרס יומיומי בעיצוב נקי שמתאים לכל לבוש', N'30:3,31:4,32:4,33:3,34:3,35:2,36:2,37:0,38:0'),
( 6, 1, N'נעלי ספורט',      N'נעל ספורט נצנצים',       N'Stride', N'בנות',    N'ורוד',   269, NULL, N'נעל ספורט עם פס נצנצים וסוליה גמישה', N'30:2,31:3,32:3,33:2,34:2,35:2,36:1,37:1,38:0'),
( 7, 1, N'נעליים אלגנטיות', N'נעל בובה לבנות',         N'Lumi',   N'בנות',    N'לבן',    189, NULL, N'נעל בובה עם רצועה ואבזם, לחגים ולאירועים', N'24:2,25:3,26:3,27:3,28:2,29:2,30:2,31:1,32:1'),
( 8, 1, N'סנדלים',          N'סנדל פרפר לבנות',        N'Lumi',   N'בנות',    N'בז''',   149, 119,  N'סנדל רצועות רך עם קישוט פרפר', N'22:3,23:4,24:4,25:4,26:3,27:3,28:2,29:2,30:1'),
( 9, 1, N'מגפיים',          N'מגף גשם',                N'Kalil',  N'יוניסקס', N'צהוב',   149, 119,  N'מגף גומי עמיד במים עם ידיות משיכה', N'22:3,23:3,24:4,25:4,26:4,27:3,28:3,29:2,30:2,31:2,32:1,33:1,34:1'),
(10, 1, N'מגפיים',          N'מגף חורף מרופד',         N'Nord',   N'בנים',    N'שחור',   249, NULL, N'מגף חורף חם עם בטנה רכה ורוכסן צד', N'28:2,29:3,30:3,31:3,32:2,33:2,34:2,35:1,36:1'),
(11, 1, N'סנדלים',          N'סנדל טבע ג''וניור',      N'Kalil',  N'יוניסקס', N'זית',    159, NULL, N'סנדל רצועות לטיולים עם סוליה אנטומית', N'24:4,25:4,26:5,27:5,28:4,29:4,30:4,31:3,32:3,33:2,34:2,35:1'),
(12, 1, N'כפכפים',          N'כפכפי בריכה',            N'Stride', N'יוניסקס', N'כחול',    59, NULL, N'כפכפי סליידס לבריכה ולים', N'24:8,25:8,26:8,27:7,28:7,29:6,30:6,31:5,32:5,33:4,34:4,35:3,36:3'),
(13, 1, N'נעליים אלגנטיות', N'נעל אלגנטית לבנים',      N'Nord',   N'בנים',    N'חום',    219, NULL, N'נעל שרוכים מעור רך לחגים ולאירועים', N'28:2,29:2,30:3,31:3,32:3,33:2,34:2,35:1,36:1'),
(14, 1, N'נעליים שטוחות',   N'בלרינה לבנות',           N'Lumi',   N'בנות',    N'אדום',   139, 109,  N'נעל בלרינה נוחה לגן ולבית הספר', N'24:3,25:4,26:4,27:3,28:3,29:3,30:2,31:2,32:1,33:1,34:1'),
(15, 1, N'נעלי צעד ראשון',  N'נעלי צעד ראשון',         N'Mini',   N'יוניסקס', N'לבן',    149, NULL, N'נעל רכה וגמישה לצעדים הראשונים, עם סקוטש', N'19:3,20:4,21:4,22:3,23:2'),
(16, 1, N'נעלי ספורט',      N'נעל ספורט ילדים לייט',   N'Stride', N'יוניסקס', N'כחול',   179, 149,  N'נעל ספורט עם סקוטש, קלה ונוחה לגן ולבית הספר', N'26:4,27:5,28:5,29:4,30:4,31:3,32:2,33:2,34:1'),
(17, 1, N'נעלי טיולים',     N'נעל טיולים ג''וניור',    N'Kalil',  N'יוניסקס', N'אפור',   279, NULL, N'נעל טיולים עמידה במים עם סוליית אחיזה', N'28:2,29:2,30:3,31:3,32:3,33:2,34:2,35:2,36:1,37:1'),

-- ======================== 2. בגדי ילדים (kids) ===========================
-- Sizes = age in years
(18, 2, N'חולצות',      N'חולצת טריקו בסיסית',     N'Mini',       N'יוניסקס', N'לבן',    49, NULL, N'חולצת כותנה 100% בגזרה נוחה', N'2:10,3-4:12,5-6:10,7-8:8,9-10:6,11-12:5'),
(19, 2, N'חולצות',      N'חולצת פסים',             N'Mini',       N'בנים',    N'כחול',   59, 45,   N'חולצת טריקו בפסי ים', N'3-4:5,5-6:6,7-8:4,9-10:3'),
(20, 2, N'חולצות',      N'חולצת פרחים',            N'Mini',       N'בנות',    N'ורוד',   59, NULL, N'חולצת טריקו עם הדפס פרחים', N'2:4,3-4:5,5-6:5,7-8:3,9-10:2'),
(21, 2, N'מכנסיים',     N'ג''ינס סקיני',           N'Urban Kids', N'בנות',    N'כחול',  119, NULL, N'ג''ינס נמתח עם גומי פנימי במותן', N'3-4:3,5-6:4,7-8:5,9-10:4,11-12:3'),
(22, 2, N'מכנסיים',     N'מכנסי ג''וגר',           N'Urban Kids', N'יוניסקס', N'אפור',   79, 59,   N'מכנסי פוטר רכים עם שרוך', N'2:5,3-4:6,5-6:6,7-8:5,9-10:4,11-12:3'),
(23, 2, N'מכנסיים',     N'מכנסי ברמודה',           N'Mini',       N'בנים',    N'חאקי',   69, NULL, N'מכנסי ברמודה מכותנה לקיץ', N'3-4:4,5-6:5,7-8:4,9-10:0,11-12:2'),
(24, 2, N'שמלות',       N'שמלת קיץ',               N'Mini',       N'בנות',    N'צהוב',   99, 79,   N'שמלת כותנה קלילה עם כתפיות', N'2:3,3-4:4,5-6:4,7-8:2,9-10:1'),
(25, 2, N'שמלות',       N'שמלה חגיגית טול',        N'Mini',       N'בנות',    N'לבן',   169, NULL, N'שמלה לאירועים עם חצאית טול', N'3-4:2,5-6:3,7-8:3,9-10:2,11-12:1'),
(26, 2, N'סווטשירטים',  N'קפוצ''ון רוכסן',         N'Urban Kids', N'יוניסקס', N'ירוק',  129, 99,   N'סווטשירט עם קפוצ''ון ורוכסן מלא', N'3-4:4,5-6:5,7-8:5,9-10:4,11-12:3'),
(27, 2, N'סווטשירטים',  N'סווטשירט הדפס', N'Mini',       N'בנים',    N'אפור',   99, NULL, N'סווטשירט פוטר עם הדפס', N'2:4,3-4:5,5-6:4,7-8:3'),
(28, 2, N'מעילים',      N'מעיל פוך קל',            N'Urban Kids', N'יוניסקס', N'שחור',  229, 179,  N'מעיל פוך קל ודוחה מים לחורף', N'3-4:3,5-6:4,7-8:4,9-10:3,11-12:2'),
(29, 2, N'מעילים',      N'מעיל גשם',               N'Urban Kids', N'יוניסקס', N'צהוב',  149, NULL, N'מעיל גשם עם קפוצ''ון וכיסים', N'2:3,3-4:4,5-6:4,7-8:3,9-10:2'),
(30, 2, N'פיג''מות',    N'פיג''מת כותנה',          N'Mini',       N'יוניסקס', N'תכלת',   89, NULL, N'סט פיג''מה ארוכה מכותנה רכה', N'2:5,3-4:6,5-6:6,7-8:5,9-10:4,11-12:3'),
(31, 2, N'בגדי ים',     N'בגד ים שלם',             N'Mini',       N'בנות',    N'טורקיז', 79, 59,   N'בגד ים עם הגנת UV 50+', N'2:3,3-4:4,5-6:4,7-8:3,9-10:2'),
(32, 2, N'בגדי ים',     N'בגד ים בוקסר',           N'Mini',       N'בנים',    N'כחול',   69, NULL, N'מכנסי ים מהירי ייבוש', N'2:3,3-4:4,5-6:4,7-8:3,9-10:2,11-12:2'),
(33, 2, N'חצאיות',      N'חצאית טוטו',             N'Mini',       N'בנות',    N'ורוד',   69, NULL, N'חצאית טול צבעונית עם גומי במותן', N'2:4,3-4:5,5-6:4,7-8:2'),
(34, 2, N'אביזרים',     N'תיק גב לגן',             N'Urban Kids', N'יוניסקס', N'אדום',  119, 99,   N'תיק גב קטן עם רצועות מרופדות', N'אחידה:8'),

-- =========================== 3. תינוקות (babies) ==========================
-- Sizes = age in months (NB = newborn), 'אחידה' = one size
(35, 3, N'בגדי גוף',       N'בגד גוף שרוול קצר - מארז 3', N'Lumi Baby', N'יוניסקס', N'לבן',     79, NULL, N'מארז 3 בגדי גוף מכותנה אורגנית', N'NB:6,0-3M:8,3-6M:8,6-12M:6,12-18M:4'),
(36, 3, N'בגדי גוף',       N'בגד גוף שרוול ארוך',         N'Lumi Baby', N'יוניסקס', N'אפור',    39, 29,   N'בגד גוף מכותנה רכה עם כפתורי לחיצה', N'0-3M:5,3-6M:6,6-12M:5,12-18M:3'),
(37, 3, N'אוברולים',       N'אוברול פליז',                N'Lumi Baby', N'יוניסקס', N'בז''',   119, NULL, N'אוברול חם עם רוכסן ורגליות', N'NB:3,0-3M:4,3-6M:4,6-12M:3'),
(38, 3, N'אוברולים',       N'אוברול כותנה מודפס',         N'Lumi Baby', N'בנות',    N'ורוד',    89, 69,   N'אוברול כותנה עם הדפס עדין', N'0-3M:3,3-6M:4,6-12M:3,12-18M:2'),
(39, 3, N'סטים',           N'סט מכנס וחולצה',             N'Mini',      N'בנים',    N'כחול',    99, NULL, N'סט כותנה של חולצה ומכנס', N'3-6M:3,6-12M:4,12-18M:3,18-24M:2'),
(40, 3, N'סטים',           N'סט יציאה מבית חולים',        N'Lumi Baby', N'יוניסקס', N'לבן',    149, NULL, N'סט 5 חלקים: בגד גוף, מכנס, כובע, כפפות וגרביים', N'NB:4,0-3M:2'),
(41, 3, N'שמלות',          N'שמלת תינוקות',               N'Mini',      N'בנות',    N'צהוב',    89, NULL, N'שמלת כותנה עם תחתונית תואמת', N'6-12M:3,12-18M:3,18-24M:2'),
(42, 3, N'מכנסיים',        N'מכנסי טייץ - מארז 2',        N'Lumi Baby', N'יוניסקס', N'אפור',    59, NULL, N'מארז 2 טייצים נמתחים מכותנה', N'0-3M:5,3-6M:5,6-12M:4,12-18M:3,18-24M:3'),
(43, 3, N'מכנסיים',        N'מכנס פוטר',                  N'Mini',      N'בנים',    N'ירוק',    49, NULL, N'מכנס פוטר רך עם גומי במותן', N'3-6M:3,6-12M:4,12-18M:4,18-24M:3'),
(44, 3, N'אביזרים',        N'כובע גרב',                   N'Lumi Baby', N'יוניסקס', N'תכלת',    29, NULL, N'כובע סרוג רך לחורף', N'אחידה:12'),
(45, 3, N'אביזרים',        N'כובע שמש',                   N'Lumi Baby', N'יוניסקס', N'בז''',    39, 29,   N'כובע רחב שוליים עם הגנת UV', N'אחידה:9'),
(46, 3, N'אביזרים',        N'סינר האכלה - מארז 3',        N'Lumi Baby', N'יוניסקס', N'צבעוני',  49, NULL, N'סינרים עמידים במים עם כיס תופס', N'אחידה:10'),
(47, 3, N'שמיכות ועטיפות', N'שמיכת עטיפה מוסלין',         N'Lumi Baby', N'יוניסקס', N'לבן',     89, NULL, N'שמיכת מוסלין נושמת 120x120 ס"מ', N'אחידה:7'),
(48, 3, N'שמיכות ועטיפות', N'שק שינה לתינוק',             N'Lumi Baby', N'יוניסקס', N'אפור',   149, 119,  N'שק שינה חם לחורף בעובי 2.5TOG', N'0-6M:3,6-18M:4,18-36M:2'),
(49, 3, N'גרביים',         N'גרביים נגד החלקה - מארז 5',  N'Mini',      N'יוניסקס', N'צבעוני',  45, NULL, N'מארז 5 זוגות גרביים עם נקודות סיליקון', N'0-6M:8,6-12M:8,12-24M:6'),
(50, 3, N'אמבטיה',         N'מגבת עם קפוצ''ון',           N'Lumi Baby', N'יוניסקס', N'לבן',     69, NULL, N'מגבת כותנה רכה עם קפוצ''ון', N'אחידה:6');

-- Insert products, keeping the ids from the list above
SET IDENTITY_INSERT dbo.Products ON;

INSERT INTO dbo.Products (Id, CategoryId, SubCategory, Name, Brand, Gender, Color, Price, SalePrice, Description)
SELECT Id, CategoryId, SubCategory, Name, Brand, Gender, Color, Price, SalePrice, Description
FROM @Seed;

SET IDENTITY_INSERT dbo.Products OFF;

-- Every product has a drawn image in the Angular app: frontend/public/images/products/<id>.svg
-- (simple drawn illustrations, one per product). The path is relative to the site, so the browser loads it from Angular.
UPDATE dbo.Products SET ImageUrl = CONCAT('/images/products/', Id, '.svg');

-- Split 'size:stock,size:stock' into rows of ProductSizes
INSERT INTO dbo.ProductSizes (ProductId, Size, SortOrder, Stock)
SELECT  s.Id,
        LEFT(p.value, CHARINDEX(':', p.value) - 1),
        p.ordinal,
        CAST(SUBSTRING(p.value, CHARINDEX(':', p.value) + 1, 10) AS INT)
FROM    @Seed AS s
CROSS APPLY STRING_SPLIT(s.Sizes, ',', 1) AS p;   -- 1 = also return position (ordinal)
GO

/* ------------------------------- Summary -------------------------------- */
SELECT  c.Name                                   AS Category,
        COUNT(DISTINCT p.Id)                     AS Products,
        COUNT(DISTINCT CASE WHEN p.SalePrice IS NOT NULL THEN p.Id END) AS OnSale,
        SUM(ps.Stock)                            AS UnitsInStock
FROM    dbo.Categories c
JOIN    dbo.Products p      ON p.CategoryId = c.Id
JOIN    dbo.ProductSizes ps ON ps.ProductId = p.Id
GROUP BY c.Id, c.Name
ORDER BY c.Id;
GO
