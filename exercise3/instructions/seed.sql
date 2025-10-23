BEGIN;

-- ─────── AUTHORS ───────────────────────────────────────────────────────────────
INSERT INTO author (author_id, name, country) VALUES
    (1, 'Arthur Conan Doyle', 'United Kingdom'),
    (2, 'J. K. Rowling',      'United Kingdom'),
    (3, 'Agatha Christie',    'United Kingdom');

SELECT setval(pg_get_serial_sequence('author','author_id'),
              (SELECT MAX(author_id) FROM author));

-- ─────── PUBLISHERS ────────────────────────────────────────────────────────────
INSERT INTO publisher (publisher_id, name, country, founded_year) VALUES
    (1, 'Penguin Books',  'United Kingdom', 1935),
    (2, 'HarperCollins',  'United States', 1989);

SELECT setval(pg_get_serial_sequence('publisher','publisher_id'),
              (SELECT MAX(publisher_id) FROM publisher));

-- ─────── CATEGORIES ───────────────────────────────────────────────────────────
INSERT INTO category (category_id, name) VALUES
    (1, 'Mystery'),
    (2, 'Fantasy'),
    (3, 'Thriller');

SELECT setval(pg_get_serial_sequence('category','category_id'),
              (SELECT MAX(category_id) FROM category));

-- ─────── BOOKS ────────────────────────────────────────────────────────────────
INSERT INTO book
        (book_id, author_id, publisher_id, category_id,
         title, price, published_on, isbn)
VALUES
    (1, 1, 1, 1, 'A Study in Scarlet',                           9.99, '1887-11-01', '978000000001'),
    (2, 2, 2, 2, 'Harry Potter and the Philosopher''s Stone',   15.00, '1997-06-26', '978000000002'),
    (3, 3, 1, 1, 'Murder on the Orient Express',                12.50, '1934-01-01', '978000000003'),
    (4, 1, 1, 1, 'The Sign of the Four',                        11.99, '1890-02-01', '978000000004'),
    (5, 2, 2, 2, 'Fantastic Beasts and Where to Find Them',      8.50, '2001-03-01', '978000000005'); -- unsold

SELECT setval(pg_get_serial_sequence('book','book_id'),
              (SELECT MAX(book_id) FROM book));

-- ─────── CUSTOMERS ────────────────────────────────────────────────────────────
INSERT INTO customer (cust_id, name, city, email) VALUES
    (1, 'John Smith',  'London',     'john@example.com'),
    (2, 'Mary Johnson','Tehran',     NULL),
    (3, 'Ali Reza',    'London',     NULL),
    (4, 'Sarah Brown', 'New York',   'sarah@example.com');

SELECT setval(pg_get_serial_sequence('customer','cust_id'),
              (SELECT MAX(cust_id) FROM customer));

-- ─────── SALES (2023-2024) ─────────────────────────────────────────────────────
INSERT INTO sale (sale_id, cust_id, sold_on, payment_method) VALUES
    (1, 1, '2024-01-15', 'Credit Card'),
    (2, 2, '2024-02-10', 'Credit Card'),
    (3, 3, '2024-03-05', 'Cash'),
    (4, 4, '2023-12-20', 'Cash');          -- outside 2024 for contrast

SELECT setval(pg_get_serial_sequence('sale','sale_id'),
              (SELECT MAX(sale_id) FROM sale));

-- ─────── SALE ITEMS (incl. a discount) ────────────────────────────────────────
INSERT INTO sale_item (sale_id, book_id, qty, unit_price) VALUES
    -- Sale 1 (co-purchase, discounted HP)
    (1, 1, 1,  9.99),
    (1, 2, 1, 13.00),     -- discount: < 15.00 list price
    -- Sale 2
    (2, 3, 2, 12.50),
    -- Sale 3 (another co-purchase)
    (3, 1, 1,  9.99),
    (3, 3, 1, 12.50),
    -- Sale 4 (2023)
    (4, 2, 1, 15.00);

-- ─────── REVIEWS (publisher 1 yes, publisher 2 partial) ───────────────────────
INSERT INTO review
        (review_id, book_id, cust_id, rating, comment, reviewed_on)
VALUES
    (1, 1, 1, 5, 'Great detective story', '2024-01-20'),
    (2, 2, 1, 4, 'Magical!',              '2024-02-20'),
    (3, 3, 4, 4, 'Classic mystery',       '2024-03-01');

SELECT setval(pg_get_serial_sequence('review','review_id'),
              (SELECT MAX(review_id) FROM review));

COMMIT;