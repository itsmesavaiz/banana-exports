-- 07_fact_market_price.sql
-- Builds: fact_market_price
-- One row per market, variety and day: Agmarknet min, max and modal price in
-- Rs per quintal. Filled by the market data step (Agmarknet files); created
-- empty here so the measures that use it build before those files arrive.
CREATE TABLE IF NOT EXISTS fact_market_price (
    price_date     DATE,
    market         VARCHAR,
    variety        VARCHAR,
    min_price      DOUBLE,
    max_price      DOUBLE,
    modal_price    DOUBLE,
    arrivals_qtl   DOUBLE,
    source         VARCHAR,
    download_date  DATE
);
