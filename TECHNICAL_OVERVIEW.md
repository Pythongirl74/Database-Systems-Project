# Technical Overview of the Database Web Application

## 1. Application Description

Beliciousweets Order Studio is a web-based database application for managing a dessert business. The system allows staff to store and manage customer records, employee records, menu items, orders, and the individual items inside each order. The application supports the four core database operations required for the project:

- Insert new records
- Retrieve and view records
- Update existing records
- Delete records

The application is built around a relational database design with five main tables:

- `customers`
- `employees`
- `menu_items`
- `orders`
- `order_items`

This design allows the business to keep customer and staff information separate from order transactions while still connecting everything through foreign keys. A customer can place many orders, an employee can process many orders, and each order can contain multiple menu items. The `order_items` table resolves the many-to-many relationship between `orders` and `menu_items`.

## 2. Overview of Technologies Utilized

The following technologies were used in the implementation:

- `Python`
  Used as the backend programming language.

- `Flask`
  Used as the web framework to define routes, process form submissions, and render pages.

- `Flask-SQLAlchemy`
  Used to connect the Flask backend to the relational database and model the database tables as Python classes.

- `SQLite`
  Used as the default relational database engine for local deployment and testing.

- `HTML`
  Used to structure the web pages.

- `CSS`
  Used to style the user interface for the Beliciousweets brand.

- `Jinja`
  Used in Flask templates to render dynamic database content on each page.

## 3. Step-by-Step Tutorial on How to Use the Application

### 3.1 Starting the Application

1. Open the project folder.
2. Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

3. Install the required packages:

```powershell
pip install -r requirements.txt
```

4. Start the Flask app:

```powershell
python app.py
```

5. Open the website in a browser:

```text
http://127.0.0.1:5000
```

### 3.2 Using the Main Features

#### Dashboard

- Open the home page to view key database statistics.
- Review a JOIN preview showing orders linked with customers and employees.
- View the featured Beliciousweets bestsellers section.

#### Customers

1. Open the `Customers` page.
2. Enter a customer name and phone number.
3. Click `Add Customer` to insert a new record.
4. Use the row inputs to modify customer information.
5. Click `Update` to save changes.
6. Click `Delete` to remove a customer.

#### Employees

1. Open the `Employees` page.
2. Enter the employee name.
3. Click `Add Employee`.
4. Edit a row directly and click `Update`.
5. Click `Delete` to remove an employee.

#### Sweet Menu

1. Open the `Sweet Menu` page.
2. Enter the dessert name and price.
3. Click `Add Menu Item`.
4. Modify an item’s name or price and click `Update`.
5. Click `Delete` to remove a menu item.

#### Orders

1. Open the `Orders` page.
2. Enter the order date and time.
3. Select the order status.
4. Select the customer who placed the order.
5. Select the employee handling the order.
6. Click `Create Order`.

Note:
The order is created first before adding products. This matches the relational design because the order header information is stored in `orders`, while the specific desserts are stored in `order_items`.

#### Order Items

1. Open the `Order Items` page.
2. Select the existing order number.
3. Choose the dessert item to add to that order.
4. Enter the quantity.
5. Click `Add to Order`.
6. Update quantity values when needed and click `Update`.
7. Click `Delete` to remove an item from the order.

The total amount for the order is recalculated automatically whenever an item is added, updated, or deleted.

#### JOIN Report

1. Open the `JOIN Report` page.
2. View the combined report of:
   `orders + customers + employees + order_items + menu_items`
3. Use this page to demonstrate the required JOIN operation in the project presentation.

## 4. Appendix: Diagrams and Schemas

### 4.1 E-R Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    EMPLOYEES ||--o{ ORDERS : processes
    ORDERS ||--o{ ORDER_ITEMS : contains
    MENU_ITEMS ||--o{ ORDER_ITEMS : appears_in

    CUSTOMERS {
        int customer_id PK
        string name
        string phone_no
    }

    EMPLOYEES {
        int employee_id PK
        string name
    }

    MENU_ITEMS {
        int item_id PK
        string name
        decimal item_price
    }

    ORDERS {
        int order_no PK
        date order_date
        time order_time
        string order_status
        decimal total_amount
        int customer_id FK
        int employee_id FK
    }

    ORDER_ITEMS {
        int order_no PK, FK
        int item_id PK, FK
        int quantity
    }
```

### 4.2 Relational Schema

```text
CUSTOMERS(
    customer_id PK,
    name,
    phone_no
)

EMPLOYEES(
    employee_id PK,
    name
)

MENU_ITEMS(
    item_id PK,
    name,
    item_price
)

ORDERS(
    order_no PK,
    order_date,
    order_time,
    order_status,
    total_amount,
    customer_id FK -> CUSTOMERS(customer_id),
    employee_id FK -> EMPLOYEES(employee_id)
)

ORDER_ITEMS(
    order_no PK FK -> ORDERS(order_no),
    item_id PK FK -> MENU_ITEMS(item_id),
    quantity
)
```

### 4.3 SQL Database Schema

```sql
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(120) NOT NULL,
    phone_no VARCHAR(25) NOT NULL
);

CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(120) NOT NULL
);

CREATE TABLE menu_items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(120) NOT NULL,
    item_price DECIMAL(10, 2) NOT NULL
);

CREATE TABLE orders (
    order_no INTEGER PRIMARY KEY AUTOINCREMENT,
    order_date DATE NOT NULL,
    order_time TIME NOT NULL,
    order_status VARCHAR(40) NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    customer_id INTEGER NOT NULL,
    employee_id INTEGER NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
);

CREATE TABLE order_items (
    order_no INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    PRIMARY KEY (order_no, item_id),
    FOREIGN KEY (order_no) REFERENCES orders(order_no),
    FOREIGN KEY (item_id) REFERENCES menu_items(item_id)
);
```

### 4.4 SQL Queries Used in the Web App

The application uses Flask-SQLAlchemy, so SQL is generated by the ORM. The following SQL statements represent the queries used by the web application.

#### Customer Queries

```sql
INSERT INTO customers (name, phone_no)
VALUES (?, ?);

SELECT customer_id, name, phone_no
FROM customers
ORDER BY customer_id;

UPDATE customers
SET name = ?, phone_no = ?
WHERE customer_id = ?;

DELETE FROM customers
WHERE customer_id = ?;
```

#### Employee Queries

```sql
INSERT INTO employees (name)
VALUES (?);

SELECT employee_id, name
FROM employees
ORDER BY employee_id;

UPDATE employees
SET name = ?
WHERE employee_id = ?;

DELETE FROM employees
WHERE employee_id = ?;
```

#### Menu Item Queries

```sql
INSERT INTO menu_items (name, item_price)
VALUES (?, ?);

SELECT item_id, name, item_price
FROM menu_items
ORDER BY item_id;

UPDATE menu_items
SET name = ?, item_price = ?
WHERE item_id = ?;

DELETE FROM menu_items
WHERE item_id = ?;
```

#### Order Queries

```sql
INSERT INTO orders (
    order_date,
    order_time,
    order_status,
    total_amount,
    customer_id,
    employee_id
)
VALUES (?, ?, ?, ?, ?, ?);

SELECT o.order_no,
       o.order_date,
       o.order_time,
       o.order_status,
       o.total_amount,
       c.name AS customer_name,
       e.name AS employee_name
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN employees e ON o.employee_id = e.employee_id
ORDER BY o.order_no DESC;

UPDATE orders
SET order_date = ?,
    order_time = ?,
    order_status = ?,
    customer_id = ?,
    employee_id = ?
WHERE order_no = ?;

DELETE FROM orders
WHERE order_no = ?;
```

#### Order Item Queries

```sql
INSERT INTO order_items (order_no, item_id, quantity)
VALUES (?, ?, ?);

SELECT oi.order_no,
       c.name AS customer_name,
       m.name AS item_name,
       m.item_price,
       oi.quantity
FROM order_items oi
JOIN orders o ON oi.order_no = o.order_no
JOIN customers c ON o.customer_id = c.customer_id
JOIN menu_items m ON oi.item_id = m.item_id
ORDER BY oi.order_no DESC, m.name ASC;

UPDATE order_items
SET quantity = ?
WHERE order_no = ? AND item_id = ?;

DELETE FROM order_items
WHERE order_no = ? AND item_id = ?;
```

#### Total Recalculation Query Logic

```sql
SELECT oi.quantity, m.item_price
FROM order_items oi
JOIN menu_items m ON oi.item_id = m.item_id
WHERE oi.order_no = ?;

UPDATE orders
SET total_amount = ?
WHERE order_no = ?;
```

#### Main JOIN Report Query

```sql
SELECT o.order_no,
       o.order_date,
       o.order_time,
       o.order_status,
       o.total_amount,
       c.name AS customer_name,
       e.name AS employee_name,
       m.name AS item_name,
       m.item_price,
       oi.quantity
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN employees e ON o.employee_id = e.employee_id
JOIN order_items oi ON o.order_no = oi.order_no
JOIN menu_items m ON oi.item_id = m.item_id
ORDER BY o.order_no DESC, m.name ASC;
```

## 5. Summary

This application satisfies the database project requirements by:

- Using an RDBMS-backed web application
- Including at least five relations
- Supporting insertion, retrieval, modification, and deletion
- Demonstrating JOIN operations between related tables
- Providing a structured relational schema suitable for real-world business use
