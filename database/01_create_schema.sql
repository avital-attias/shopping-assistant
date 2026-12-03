/* =====================================================================
   01_create_schema.sql
   Creates the ShopDb database and its tables.
   Safe to re-run: drops and recreates the tables (all data is reset).
   Server: localhost\MSSQLSERVER01 (SQL Server 2025)
   ===================================================================== */

IF DB_ID(N'ShopDb') IS NULL
    CREATE DATABASE ShopDb;
GO

USE ShopDb;
GO

-- Drop in reverse dependency order so foreign keys don't block us
DROP TABLE IF EXISTS dbo.ProductSizes;
DROP TABLE IF EXISTS dbo.Products;
DROP TABLE IF EXISTS dbo.Categories;
GO

/* ---------------------------------------------------------------------
   Categories — the top-level store sections (kids shoes, kids clothes, babies)
   Code  = stable English key used by the code / AI tools
   Name  = Hebrew display name shown in the UI
   --------------------------------------------------------------------- */
CREATE TABLE dbo.Categories (
    Id    INT          NOT NULL PRIMARY KEY,
    Code  VARCHAR(20)  NOT NULL UNIQUE,
    Name  NVARCHAR(50) NOT NULL
);
GO

/* ---------------------------------------------------------------------
   Products — one row per product (a color variant is its own product)
   FinalPrice is computed automatically: the sale price if there is one,
   otherwise the regular price. Searches by budget use FinalPrice.
   --------------------------------------------------------------------- */
CREATE TABLE dbo.Products (
    Id           INT            IDENTITY(1,1) NOT NULL PRIMARY KEY,
    CategoryId   INT            NOT NULL REFERENCES dbo.Categories(Id),
    SubCategory  NVARCHAR(50)   NOT NULL,          -- e.g. N'נעלי ספורט', N'חולצות'
    Name         NVARCHAR(100)  NOT NULL,
    Brand        NVARCHAR(50)   NOT NULL,
    Gender       NVARCHAR(20)   NOT NULL,          -- בנים / בנות / יוניסקס
    Color        NVARCHAR(30)   NOT NULL,
    Price        DECIMAL(10,2)  NOT NULL,
    SalePrice    DECIMAL(10,2)  NULL,              -- NULL = not on sale
    FinalPrice   AS COALESCE(SalePrice, Price) PERSISTED,
    Description  NVARCHAR(500)  NOT NULL,
    ImageUrl     NVARCHAR(300)  NULL,

    CONSTRAINT CK_Products_Price     CHECK (Price > 0),
    CONSTRAINT CK_Products_SalePrice CHECK (SalePrice IS NULL OR (SalePrice > 0 AND SalePrice < Price))
);
GO

/* ---------------------------------------------------------------------
   ProductSizes — which sizes exist for each product and how many are
   in stock. Size is text because sizes differ by category:
     shoes  -> '22', '34'   (European kids shoe sizes)
     kids   -> '3-4', '7-8'   (age in years)
     babies -> '0-3M', '6-12M' (age in months), 'אחידה' = one size
   SortOrder keeps sizes in a natural order for display.
   --------------------------------------------------------------------- */
CREATE TABLE dbo.ProductSizes (
    Id         INT           IDENTITY(1,1) NOT NULL PRIMARY KEY,
    ProductId  INT           NOT NULL REFERENCES dbo.Products(Id) ON DELETE CASCADE,
    Size       NVARCHAR(20)  NOT NULL,
    SortOrder  INT           NOT NULL,
    Stock      INT           NOT NULL,

    CONSTRAINT CK_ProductSizes_Stock CHECK (Stock >= 0),
    CONSTRAINT UQ_ProductSizes UNIQUE (ProductId, Size)
);
GO

-- Indexes for the most common searches (by category, by budget, by size)
CREATE INDEX IX_Products_CategoryId  ON dbo.Products(CategoryId);
CREATE INDEX IX_Products_FinalPrice  ON dbo.Products(FinalPrice);
CREATE INDEX IX_ProductSizes_Size    ON dbo.ProductSizes(Size) INCLUDE (ProductId, Stock);
GO

PRINT N'Schema created successfully.';
