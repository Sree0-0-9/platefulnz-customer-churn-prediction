-- The first paid month defines the cohort. Count distinct buyers, not orders.
CREATE TEMP VIEW buyers AS
SELECT customer, min(period) AS joined, 12-max(period) AS recency,
       count(DISTINCT order_id) AS frequency, sum(cents)/100.0 AS monetary
FROM payments GROUP BY customer;

CREATE TEMP VIEW retention AS
WITH RECURSIVE ages(age) AS (VALUES(0) UNION ALL SELECT age+1 FROM ages WHERE age<11),
base AS (SELECT joined, count(*) AS starters FROM buyers GROUP BY joined),
observed AS (
 SELECT b.joined, p.period-b.joined AS age, count(DISTINCT b.customer) AS active
 FROM payments p JOIN buyers b USING(customer) GROUP BY b.joined,p.period-b.joined
)
SELECT b.joined,a.age,b.starters,COALESCE(o.active,0) AS active
FROM base b CROSS JOIN ages a
LEFT JOIN observed o ON b.joined=o.joined AND a.age=o.age
WHERE b.joined+a.age<=12;

SELECT * FROM buyers ORDER BY customer;
