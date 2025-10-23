DROP SCHEMA public CASCADE;
CREATE SCHEMA public;

CREATE TABLE author (
    author_id     SERIAL PRIMARY KEY,
    name          TEXT NOT NULL,
    country       TEXT
);

CREATE TABLE publisher (
    publisher_id  SERIAL PRIMARY KEY,
    name          TEXT NOT NULL,
    country       TEXT,
    founded_year  SMALLINT,
    CONSTRAINT publisher_name_unique UNIQUE (name)
);

CREATE TABLE category (
    category_id   SERIAL PRIMARY KEY,
    name          TEXT NOT NULL,
    CONSTRAINT category_name_unique UNIQUE (name)
);

CREATE TABLE book (
    book_id       SERIAL PRIMARY KEY,
    author_id     INTEGER  NOT NULL REFERENCES author(author_id),
    publisher_id  INTEGER  REFERENCES publisher(publisher_id),
    category_id   INTEGER  REFERENCES category(category_id),
    title         TEXT     NOT NULL,
    price         NUMERIC(8,2),
    published_on  DATE,
    isbn          TEXT UNIQUE
);

CREATE TABLE customer (
    cust_id       SERIAL PRIMARY KEY,
    name          TEXT NOT NULL,
    city          TEXT,
    email         TEXT,
    CONSTRAINT email_unique UNIQUE (email)
);

CREATE TABLE sale (
    sale_id       SERIAL PRIMARY KEY,
    cust_id       INTEGER NOT NULL REFERENCES customer(cust_id),
    sold_on       DATE    NOT NULL DEFAULT CURRENT_DATE,
    payment_method TEXT
);

CREATE TABLE sale_item (
    sale_id       INTEGER NOT NULL REFERENCES sale(sale_id) ON DELETE CASCADE,
    book_id       INTEGER NOT NULL REFERENCES book(book_id),
    qty           INTEGER NOT NULL CHECK (qty > 0),
    unit_price    NUMERIC(8,2) NOT NULL,
    PRIMARY KEY (sale_id, book_id)
);

CREATE TABLE review (
    review_id     SERIAL PRIMARY KEY,
    book_id       INTEGER NOT NULL REFERENCES book(book_id) ON DELETE CASCADE,
    cust_id       INTEGER NOT NULL REFERENCES customer(cust_id) ON DELETE CASCADE,
    rating        SMALLINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment       TEXT,
    reviewed_on   DATE     NOT NULL DEFAULT CURRENT_DATE,
    CONSTRAINT one_review_per_customer UNIQUE (book_id, cust_id)
);