# 📚 Database Design Coursework — SUT (Spring 2025)
![Language](https://img.shields.io/badge/Language-SQL_|_Python-blue)
![Database](https://img.shields.io/badge/Database-PostgreSQL-blueviolet)
![Tool](https://img.shields.io/badge/Tool-pgAdmin-yellow)

This repository contains my coursework for the **Database Design** course at **Sharif University of Technology (SUT)**, completed during **Semester 4, Spring 2025**.    
The assignments cover fundamental concepts in **ER modeling**, **database design**, **SQL programming**, **query optimization**, and **database theory**.

---

## 📂 Repository Structure
- `exercise1/`
    - assignment1_description.jpg
    - student_organization.sql
    - table_designing.pdf
- `exercise2/`
    - assignment2_description.pdf
    - ER_model.pdf
    - football_leagues.sql
    - table_designing.pdf
- `exercise3/`
    - `instructions/`
    - `solutions/`
        - relational_algebra_and_calculus.pdf
        - relational_algebra_and_calculus_2.pdf
        - selects.sql
- `exercise4/`
    - analysis_1/
    - analysis_2.pdf
    - assignment4_description.pdf
    - insert_much_random_data_football_league_database.py
    - insert_random_data_football_league_database.py

---

## 🗂️ Repository Overview
The repository consists of **four main exercises**, each focusing on a different aspect of relational databases using **PostgreSQL** as the main DBMS.

### Exercise 1 — Table Design and Implementation
- Define and implement tables using **PostgreSQL DDL** (`CREATE TABLE`, `ALTER TABLE`, etc.).
- Specify **primary**, **foreign**, and **unique** constraints.
- Validate referential integrity between tables.

### Exercise 2 — ER Modeling and Schema Mapping
- Design **Entity–Relationship (ER)** diagrams for a given case study.
- Map the ER model into relational schemas.
- Implement the schema in PostgreSQL.

### Exercise 3 — Query Writing and Theoretical Foundations
- Implement **19 SQL queries**, ranging from basic to complex multi-table joins, nested queries, aggregation, and set operations.
- Express selected queries using:
  - **Relational Algebra**
  - **Tuple Relational Calculus**
- Evaluate query correctness and performance.

### Exercise 4 — Query Optimization and Indexing
- Design and execute **10 SQL queries**.
- Use PostgreSQL’s `EXPLAIN` and `EXPLAIN ANALYZE` to analyze query performance.
- Add suitable **indexes** to improve efficiency.
- Compare and document the execution plans **before and after indexing**.

---

## 🐍 Python Integration

Two **Python scripts** is included to automate data insertion into the database in `exercise4/`.  
It uses the **psycopg2** library to connect to PostgreSQL and populate tables with test data.

### Usage
```bash
python insert_much_random_data_football_league_database.py
```

You may need to adjust the database connection parameters in the script:

```
DBNAME = "football_leagues"
DBUSER = "postgres"
DBHOST = "localhost"
DBPORT = 5432
DBPASS = os.environ.get("POSTGRES_PASSWORD")
conn = psycopg2.connect(dbname=DBNAME, user=DBUSER, password=DBPASS, host=DBHOST, port=DBPORT)
```

---

## 🚀 How to Run
Follow these steps to set up and run the project locally using **PostgreSQL** and **Python**.

### 1. Install Requirements

#### Install PostgreSQL
Download and install PostgreSQL (version 14 or later):
- [PostgreSQL Downloads](https://www.postgresql.org/download/)

During installation:
- Set a password for the default `postgres` user.
- Optionally, install **pgAdmin** (a graphical tool to view and manage databases).

Verify the installation:
```bash
psql --version
```

#### Install Python and Dependencies
Make sure Python is installed:
```bash
python --version
```
Then install the required Python libraries like psycopg2:
```bash
pip install psycopg2
```

### 2. Create the Database
Open your terminal or `psql` shell and create a new database (for example, `db_course`):
```bash
createdb db_course
```

Or from inside `psql`:
```
CREATE DATABASE db_course;
```

Alternatively, using **pgAdmin**:
- Connect to your server.
- Create a new database named `db_course`.
- Open and execute your table creation script (e.g., `exercise1/student_organization.sql`).

### 3. Run and Test Queries
- Open a terminal and enter the PostgreSQL shell:
```bash
psql -d db_course
```
- Run SQL queries interactively or execute files:
```bash
\i Exercise_3/selects.sql
```

### 4. Optional GUI Work
- Use **pgAdmin** to visualize data, create ER diagrams, view data in tables or inspect query plans more easily.  
- **Tip**: Use **pgAdmin** for schema creation and visualization, and **psql** for experimenting with `SELECT`, `EXPLAIN`, and `ANALYZE` commands

---

## 👨‍🏫 Course Info
- Course: Database Design (CE)
- University: Sharif University of Technology (SUT)
- Semester: Spring 2025 (4th Semester)


## 🧾 License
- Licensed under the **MIT License**.
- Intended for academic and educational use only — see `LICENSE` for details


## 🧑‍💻 Authors
- **Amir Mohammad Sharbati** — Main author and developer of the works **in this repository** (all exercises except the two analysis documents listed below).
- **Alireza Elmifard** — Contributed the following analysis documents included for completeness: 
  - `relational_algebra_calculus_2.pdf` (Exercise 3)
  - `analysis_2.pdf` (Exercise 4)
  