/*  1
Query: Monthly orders and revenue (delivered orders only)

Q: Why COUNT(DISTINCT o.order_id)?
A: After joining, an order with several items appears in several rows,
   so DISTINCT counts each order once.

Q: How is revenue defined?
A: Sum of item prices for delivered orders, excluding freight.

Finding: Nov 2017 had the highest revenue (about R$ 988K, 7,289 orders).
*/
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(i.price), 2) AS revenue
FROM insightpilot.orders AS o
JOIN insightpilot.order_items AS i
    ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month;

/*  2
Query: Top 5 revenue days in November 2017 (delivered orders only)

Q: Why did you write this query?
A: November 2017 had the highest monthly revenue, so I drilled down
   to days to find what caused it.

Q: Why use >= '2017-11-01' AND < '2017-12-01'?
A: It includes the whole of 30 November, with all times of the day.
   BETWEEN ending on '2017-11-30' would miss orders after midnight
   at the start of that day.

Q: What does DATE() do?
A: It removes the time, so orders can be grouped by day.

Q: How do you get the top 5?
A: ORDER BY revenue DESC, then LIMIT 5.

Finding: 24 Nov 2017 (Black Friday) had the highest revenue, R$ 149,916.58
from 1,147 orders, about 2.5 times the next best day (25 Nov, R$ 59,928.51).
*/
SELECT
    DATE(o.order_purchase_timestamp) AS order_date,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(i.price), 2) AS revenue
FROM insightpilot.orders AS o
JOIN insightpilot.order_items AS i
    ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
  AND o.order_purchase_timestamp >= '2017-11-01'
  AND o.order_purchase_timestamp < '2017-12-01'
GROUP BY order_date
ORDER BY revenue DESC
LIMIT 5;




/*  3
Query: Top 10 product categories by revenue (delivered orders only)

Q: Why join four tables?
A: orders has the status, order_items has the price, products has the
   category and the translation table has the English name.

Q: Why LEFT JOIN for the translation table?
A: Some categories may have no translation. LEFT JOIN keeps their sales.

Q: What does COALESCE do?
A: It returns the first value that is not NULL, so the original name
   appears when the English name is missing.

Finding: health_beauty is the top category with about R$ 1.2M, followed
by watches_gifts and bed_bath_table.
*/
SELECT
    COALESCE(t.product_category_name_english,
             p.product_category_name) AS category,
    COUNT(*) AS items_sold,
    ROUND(SUM(i.price), 2) AS revenue
FROM insightpilot.orders AS o
JOIN insightpilot.order_items AS i
    ON o.order_id = i.order_id
JOIN insightpilot.products AS p
    ON i.product_id = p.product_id
LEFT JOIN insightpilot.product_category_name_translation AS t
    ON p.product_category_name = t.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY category
ORDER BY revenue DESC
LIMIT 10;



/*   4
Query: Review score for late vs on-time deliveries

Q: Why this analysis?
A: To check whether delivery delay is linked to customer ratings.

Q: How did you define "late"?
A: Delivered on a date after the estimated delivery date.

Q: Why use DATE()?
A: The estimated date has no real time, so an order delivered on that
   day should count as on time.

Q: Why exclude blank delivery dates?
A: We cannot tell whether those orders were late.

Q: Does this prove delay causes low ratings?
A: No. It shows a relationship, not proof of cause.

Finding: On-time orders average a review score of 4.29, but late orders
average only 2.27.
*/
SELECT
    CASE
        WHEN DATE(o.order_delivered_customer_date)
             > DATE(o.order_estimated_delivery_date) THEN 'Late'
        ELSE 'On time'
    END AS delivery_status,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(AVG(r.review_score), 2) AS avg_review_score
FROM insightpilot.orders AS o
JOIN insightpilot.order_reviews AS r
    ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery_status;



/*  5
Query: Late delivery percentage by customer state

Q: Why a percentage instead of a count?
A: Big states have more orders, so counts alone would be unfair.

Q: How does AVG give a percentage?
A: The condition returns 1 for late and 0 for on time. The average of
   these, times 100, is the late percentage.

Q: Why use HAVING?
A: It removes states with few orders after grouping, because their
   percentages are less reliable.

Finding: Among states with at least 500 orders, Maranhao (MA) has the
highest late percentage at 17.43%, then CE (13.76%), BA (12.16%), RJ (12.11%)
and PA (11.21%). States with fewer than 500 orders are excluded.
*/
SELECT
    c.customer_state,
    COUNT(*) AS total_orders,
    ROUND(AVG(DATE(o.order_delivered_customer_date)
              > DATE(o.order_estimated_delivery_date)) * 100, 2)
        AS late_percentage
FROM insightpilot.orders AS o
JOIN insightpilot.customers AS c
    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state
HAVING COUNT(*) >= 500
ORDER BY late_percentage DESC
LIMIT 10;



/*  6
Query: Top 5 states by revenue (delivered orders only)

Q: Why join three tables?
A: orders has the status, order_items has the price and customers has
   the state. We need all three to get revenue by state.

Q: Why group by customer_state?
A: To add up the revenue of all orders from each state.

Q: How did you check the AI answer?
A: The AI box wrote this same query for "Which 5 states have the
   highest revenue?" and the totals matched my manual SQL.

Finding: SP leads with about R$ 5.07M (roughly 38% of the total),
then RJ (R$ 1.76M), MG (R$ 1.55M), RS (R$ 0.73M) and PR (R$ 0.67M).
The top 3 states make up about 63% of all revenue.
*/
SELECT
    c.customer_state,
    ROUND(SUM(oi.price), 2) AS revenue
FROM insightpilot.orders AS o
JOIN insightpilot.order_items AS oi
    ON o.order_id = oi.order_id
JOIN insightpilot.customers AS c
    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY revenue DESC
LIMIT 5;
