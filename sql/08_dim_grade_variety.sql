-- 08_dim_grade_variety.sql
-- Builds: dim_grade, dim_variety
-- Maps every register label to one clean grade (Export, Local A, Local B) and one
-- clean variety. Proposed mapping, open points 3 and 7 in the design document;
-- a change from the client is one edit to this file.
CREATE OR REPLACE TABLE dim_grade AS
SELECT * FROM (VALUES
    ('Export', 'Export'), ('EXP', 'Export'), ('Carton', 'Export'),
    ('A', 'Local A'), ('Local A', 'Local A'), ('First', 'Local A'), ('A+', 'Local A'),
    ('B', 'Local B'), ('Local B', 'Local B'), ('Chhota', 'Local B'), ('Second', 'Local B')
) t(grade_raw, grade);

CREATE OR REPLACE TABLE dim_variety AS
SELECT * FROM (VALUES
    ('G-9', 'Grand Naine (G-9)'), ('G9', 'Grand Naine (G-9)'),
    ('Grand Naine', 'Grand Naine (G-9)'), ('Jain G-9', 'Grand Naine (G-9)'),
    ('Basrai', 'Basrai'), ('Dwarf Cavendish', 'Dwarf Cavendish'),
    ('Shrimanti', 'Shrimanti'), ('Local', 'Local')
) t(variety_raw, variety);
