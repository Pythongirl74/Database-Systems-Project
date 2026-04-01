# Restaurant Order Management System

This project implements the proposed Restaurant Order Management System as a Flask web application backed by a relational database.

## Features

- Five related tables: `customers`, `employees`, `menu_items`, `orders`, and `order_items`
- Insert, update, delete, and retrieve operations for every relation
- A JOIN-based order summary report that combines order, customer, employee, and menu item data
- Seeded sample data for presentation/demo use

## Tech Stack

- Python
- Flask
- Flask-SQLAlchemy
- SQLite by default through SQLAlchemy

## Run Locally

1. Create a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Start the app:

```powershell
python app.py
```

4. Open `http://127.0.0.1:5000`

## Notes

- The app uses SQLAlchemy, so you can switch from SQLite to MySQL by setting `DATABASE_URL` before starting the server.
- Example MySQL connection string: `mysql+pymysql://root:password@localhost/restaurant_db`
- Database tables are created automatically the first time the app starts.
