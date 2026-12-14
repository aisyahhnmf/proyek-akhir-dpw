BEGIN TRANSACTION;

CREATE OR REPLACE TABLE dim_city AS
SELECT row_number() OVER (ORDER BY city) AS city_key, city, latitude, longitude
FROM cities;

CREATE OR REPLACE TABLE dim_date AS
SELECT DISTINCT date_key, date, year(date) AS year, month(date) AS month,
       dayname(date) AS day_name, isodow(date) IN (6, 7) AS is_weekend
FROM staging;

CREATE OR REPLACE TABLE fact_air_quality AS
SELECT c.city_key, s.date_key, s.hour, s.pm2_5, s.pm10, s.carbon_monoxide,
       s.nitrogen_dioxide, s.ozone, s.is_outlier
FROM staging s JOIN dim_city c USING (city);

CREATE OR REPLACE VIEW mart_daily AS
SELECT c.city, d.date, avg(f.pm2_5) AS pm2_5, avg(f.pm10) AS pm10,
       max(f.pm2_5) AS pm2_5_max, count(*) AS n_hours
FROM fact_air_quality f
JOIN dim_city c USING (city_key)
JOIN dim_date d USING (date_key)
GROUP BY ALL;

COMMIT;
