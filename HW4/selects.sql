-- 1) ============================================================
SELECT title, price FROM book WHERE price < 10;


-- 2) Both of these queries are correct ==========================
SELECT DISTINCT name FROM customer 
    JOIN sale ON customer.cust_id = sale.cust_id WHERE city = 'London';
-- second one
SELECT name FROM customer WHERE city = 'London' AND 
    EXISTS (SELECT cust_id FROM sale WHERE customer.cust_id = sale.cust_id);


-- 3) Join of three tables =======================================
SELECT DISTINCT author.name AS author_name, category.name AS category_name 
    FROM author JOIN book ON author.author_id = book.author_id 
                JOIN category ON book.category_id = category.category_id;


-- 4) ============================================================
SELECT AVG(unit_price) AS avg_unit_price FROM sale_item;


-- 5) ============================================================
SELECT book_id, title FROM book WHERE NOT EXISTS 
    (SELECT * FROM sale_item WHERE book.book_id = sale_item.book_id);


-- 6) ============================================================
WITH book_sale AS (
    SELECT book.book_id, book.title, sale_item.sale_id FROM book 
    JOIN sale_item ON book.book_id = sale_item.book_id)

    SELECT DISTINCT s1.title, s2.title FROM book_sale s1 JOIN
    book_sale s2 ON s1.sale_id = s2.sale_id AND s1.book_id < s2.book_id;


-- 7) ============================================================
SELECT DISTINCT p1.name FROM publisher AS p1 JOIN
book ON p1.publisher_id = book.publisher_id WHERE NOT EXISTS (
SELECT review.book_id FROM publisher AS p2 JOIN
book ON p2.publisher_id = book.publisher_id JOIN
review ON book.book_id = review.book_id where p2.publisher_id = p1.publisher_id);


--8) ============================================================
SELECT title FROM 
(SELECT book_id, SUM(qty) AS count FROM sale_item GROUP BY book_id) AS count_book 
FULL JOIN book ON book.book_id = count_book.book_id WHERE price < 10 OR count > 500;


--9) ============================================================
SELECT author.author_id, SUM(sale_item.qty * sale_item.unit_price) AS total_revenue FROM sale_item
JOIN book ON book.book_id = sale_item.book_id JOIN 
author ON author.author_id = book.author_id GROUP BY author.author_id;


--10) ============================================================
SELECT author.author_id, SUM(sale_item.qty * sale_item.unit_price) AS total_revenue FROM sale_item
JOIN book ON book.book_id = sale_item.book_id JOIN 
author ON author.author_id = book.author_id GROUP BY author.author_id
HAVING SUM(sale_item.qty * sale_item.unit_price) > 5000;


-- 11) ============================================================
SELECT category.name AS category_name, ROUND(AVG(rating), 2) AS avg_rating 
    FROM category JOIN book ON book.category_id = category.category_id 
    JOIN review ON book.book_id = review.book_id GROUP BY category.name;


-- 12) Both of these queries are correct ===========================
SELECT DISTINCT name FROM customer WHERE email IS NULL 
    AND EXISTS (SELECT * FROM sale WHERE sale.cust_id = customer.cust_id);
-- second one
SELECT  DISTINCT name FROM customer 
    JOIN sale ON customer.cust_id = sale.cust_id WHERE email IS NULL;


-- 13) ============================================================
WITH doyle_books AS (SELECT book.book_id FROM book JOIN
    author ON book.author_id = author.author_id AND author.name = 'Arthur Conan Doyle'),

    join_data AS (SELECT customer.cust_id, doyle_books.book_id FROM customer JOIN
    sale ON customer.cust_id = sale.cust_id JOIN 
    sale_item ON sale.sale_id = sale_item.sale_id JOIN
    doyle_books ON sale_item.book_id = doyle_books.book_id),

    not_read AS (SELECT customer.cust_id, doyle_books.book_id FROM 
    customer CROSS JOIN doyle_books WHERE
    NOT EXISTS (SELECT * FROM join_data WHERE join_data.cust_id = customer.cust_id AND join_data.book_id = doyle_books.book_id))

    SELECT DISTINCT cust_id FROM customer WHERE NOT EXISTS (
    SELECT * FROM not_read WHERE customer.cust_id = not_read.cust_id);

---------- Second one: We write this for converting SQL to relational calculus better. 
SELECT DISTINCT c.cust_id FROM customer AS c WHERE NOT EXISTS (
    SELECT 1 FROM book AS b JOIN author AS a ON b.author_id = a.author_id WHERE a.name = 'Arthur Conan Doyle'
    AND NOT EXISTS (
        SELECT 1 FROM sale AS s JOIN sale_item AS si ON s.sale_id = si.sale_id 
        WHERE s.cust_id = c.cust_id AND si.book_id = b.book_id
    )
);


-- 14) ============================================================
WITH j5 AS (SELECT customer.cust_id,  author.name AS author_name FROM customer JOIN
    sale ON customer.cust_id = sale.cust_id JOIN 
    sale_item ON sale.sale_id = sale_item.sale_id JOIN
    book ON sale_item.book_id = book.book_id JOIN
    author ON book.author_id = author.author_id 
    WHERE customer.city = 'London'),

    not_read AS (SELECT customer.cust_id, author.name FROM 
    customer CROSS JOIN author WHERE customer.city = 'London' 
    AND NOT EXISTS (SELECT * FROM j5 WHERE j5.cust_id = customer.cust_id AND j5.author_name = author.name))

    SELECT DISTINCT name FROM author WHERE NOT EXISTS (
    SELECT * FROM not_read WHERE author.name = not_read.name);

---------- Second one: We write this for converting SQL to relational calculus better. 
SELECT DISTINCT author.name FROM author WHERE NOT EXISTS (
    SELECT 1 FROM customer WHERE customer.city = 'London'
    AND NOT EXISTS (
        SELECT 1 FROM sale JOIN sale_item ON sale.sale_id = sale_item.sale_id
        JOIN book ON sale_item.book_id = book.book_id
        WHERE sale.cust_id = customer.cust_id AND book.author_id = author.author_id
    )
);


-- 15) ============================================================
WITH book_count_sold_month2024 AS (
    SELECT  EXTRACT(month FROM sold_on) AS month, book_id, SUM(qty) AS units_sold FROM 
    (SELECT sale_item.sale_id, book_id, qty, sold_on FROM sale_item JOIN sale ON sale_item.sale_id = sale.sale_id) sale_data
    WHERE EXTRACT(YEAR FROM sold_on) = 2024
    GROUP BY book_id, EXTRACT(month FROM sold_on)
),
max_count_month2024 AS (
    SELECT month, MAX(units_sold) AS units_sold FROM book_count_sold_month2024 
    GROUP BY month
)
SELECT t1.month, MIN(t1.book_id) AS book_id, t1.units_sold FROM book_count_sold_month2024 t1 
    JOIN max_count_month2024 t2 ON t1.month = t2.month AND t1.units_sold = t2.units_sold
    GROUP BY t1.month, t1.units_sold ORDER BY month ASC;


-- 16) ============================================================
SELECT publisher_id, SUM(qty) AS disc_items FROM sale_item JOIN
book ON book.book_id = sale_item.book_id JOIN
sale ON sale_item.sale_id = sale.sale_id
WHERE price > unit_price AND EXTRACT(YEAR FROM sold_on) = 2024
GROUP BY publisher_id ORDER BY publisher_id;

-- 17) ============================================================
SELECT publisher_id FROM sale_item JOIN
book ON book.book_id = sale_item.book_id JOIN
sale ON sale_item.sale_id = sale.sale_id
WHERE EXTRACT(YEAR FROM sold_on) = 2024
GROUP BY publisher_id HAVING  SUM(qty) FILTER(WHERE price > unit_price) > SUM(qty)/4;


-- 18) ============================================================
WITH RECURSIVE 
    couple_book AS (
        SELECT s1.sale_id, s1.book_id AS b1, s2.book_id AS b2 FROM sale_item s1 JOIN
        sale_item s2 ON s1.sale_id = s2.sale_id AND s1.book_id <> s2.book_id
    ),
    
    co_purchase_42 AS(
    (SELECT sale_id, b2 FROM couple_book WHERE b1 = 42) UNION 
    SELECT couple_book.sale_id, couple_book.b2 FROM couple_book, co_purchase_42 WHERE co_purchase_42.b2 = couple_book.b1)

    SELECT DISTINCT co_purchase_42.b2 AS book_id, book.title FROM co_purchase_42 JOIN 
    book ON book.book_id = co_purchase_42.b2 WHERE co_purchase_42.b2 <> 42 ORDER BY book_id ASC;

-- 19) ============================================================
WITH RECURSIVE all_days AS (
    SELECT DATE '2024-01-01' AS day UNION
    SELECT DATE (day + INTERVAL '1 day') FROM all_days WHERE day < DATE '2024-12-31'
) SELECT day FROM all_days WHERE NOT EXISTS 
(SELECT sold_on FROM sale WHERE day = sold_on) ORDER BY day;

