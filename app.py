from __future__ import annotations

import os
from datetime import date, datetime, time
from decimal import Decimal

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func, select


app = Flask(__name__)
app.config["SECRET_KEY"] = "restaurant-order-system"
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///restaurant.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Customer(db.Model):
    __tablename__ = "customers"

    customer_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone_no = db.Column(db.String(25), nullable=False)

    orders = db.relationship("Order", back_populates="customer", cascade="all, delete")


class Employee(db.Model):
    __tablename__ = "employees"

    employee_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)

    orders = db.relationship("Order", back_populates="employee", cascade="all, delete")


class MenuItem(db.Model):
    __tablename__ = "menu_items"

    item_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    item_price = db.Column(db.Numeric(10, 2), nullable=False)

    order_items = db.relationship("OrderItem", back_populates="menu_item", cascade="all, delete")


class Order(db.Model):
    __tablename__ = "orders"

    order_no = db.Column(db.Integer, primary_key=True)
    order_date = db.Column(db.Date, nullable=False)
    order_time = db.Column(db.Time, nullable=False)
    order_status = db.Column(db.String(40), nullable=False)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.customer_id"), nullable=False)
    employee_id = db.Column(db.Integer, db.ForeignKey("employees.employee_id"), nullable=False)

    customer = db.relationship("Customer", back_populates="orders")
    employee = db.relationship("Employee", back_populates="orders")
    order_items = db.relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
    )


class OrderItem(db.Model):
    __tablename__ = "order_items"

    order_no = db.Column(db.Integer, db.ForeignKey("orders.order_no"), primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey("menu_items.item_id"), primary_key=True)
    quantity = db.Column(db.Integer, nullable=False)

    order = db.relationship("Order", back_populates="order_items")
    menu_item = db.relationship("MenuItem", back_populates="order_items")


def parse_decimal(value: str, default: str = "0.00") -> Decimal:
    raw = value.strip() if value else default
    return Decimal(raw).quantize(Decimal("0.01"))


def parse_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def parse_time(value: str) -> time:
    return datetime.strptime(value, "%H:%M").time()


def refresh_order_total(order: Order) -> None:
    total = Decimal("0.00")
    for line in order.order_items:
        total += Decimal(line.quantity) * Decimal(line.menu_item.item_price)
    order.total_amount = total.quantize(Decimal("0.01"))


def seed_database() -> None:
    if Customer.query.first():
        return

    customers = [
        Customer(name="Ava Thompson", phone_no="905-555-0101"),
        Customer(name="Noah Bennett", phone_no="905-555-0102"),
        Customer(name="Mia Lopez", phone_no="905-555-0103"),
    ]
    employees = [
        Employee(name="Bella Carter"),
        Employee(name="Maya Brooks"),
    ]
    menu_items = [
        MenuItem(name="Red Velvet Dream Cupcake", item_price=Decimal("4.75")),
        MenuItem(name="Strawberry Shortcake Cupcake", item_price=Decimal("4.95")),
        MenuItem(name="Brown Butter Chocolate Chip Cookie", item_price=Decimal("3.50")),
        MenuItem(name="Cookies and Cream Stuffed Cookie", item_price=Decimal("4.25")),
        MenuItem(name="Lemon Raspberry Mini Cheesecake", item_price=Decimal("6.25")),
        MenuItem(name="Salted Caramel Cake Jar", item_price=Decimal("6.95")),
    ]

    db.session.add_all(customers + employees + menu_items)
    db.session.flush()

    order = Order(
        order_date=date.today(),
        order_time=datetime.now().time().replace(second=0, microsecond=0),
        order_status="Preparing",
        total_amount=Decimal("0.00"),
        customer_id=customers[0].customer_id,
        employee_id=employees[0].employee_id,
    )
    db.session.add(order)
    db.session.flush()

    db.session.add_all(
        [
            OrderItem(order_no=order.order_no, item_id=menu_items[0].item_id, quantity=2),
            OrderItem(order_no=order.order_no, item_id=menu_items[2].item_id, quantity=3),
            OrderItem(order_no=order.order_no, item_id=menu_items[5].item_id, quantity=1),
        ]
    )
    refresh_order_total(order)
    db.session.commit()


def refresh_demo_branding() -> None:
    legacy_names = {
        "Jordan Lee": "Bella Carter",
        "Taylor Singh": "Maya Brooks",
        "Classic Burger": ("Red Velvet Dream Cupcake", Decimal("4.75")),
        "Caesar Salad": ("Strawberry Shortcake Cupcake", Decimal("4.95")),
        "Fries": ("Brown Butter Chocolate Chip Cookie", Decimal("3.50")),
        "Lemonade": ("Cookies and Cream Stuffed Cookie", Decimal("4.25")),
    }

    for employee in Employee.query.all():
        if employee.name in legacy_names and isinstance(legacy_names[employee.name], str):
            employee.name = legacy_names[employee.name]

    for item in MenuItem.query.all():
        replacement = legacy_names.get(item.name)
        if replacement and isinstance(replacement, tuple):
            item.name = replacement[0]
            item.item_price = replacement[1]

    if MenuItem.query.count() == 4:
        extra_items = [
            MenuItem(name="Lemon Raspberry Mini Cheesecake", item_price=Decimal("6.25")),
            MenuItem(name="Salted Caramel Cake Jar", item_price=Decimal("6.95")),
        ]
        db.session.add_all(extra_items)

    for order in Order.query.all():
        refresh_order_total(order)

    db.session.commit()


with app.app_context():
    db.create_all()
    seed_database()
    refresh_demo_branding()


@app.route("/")
def home():
    dashboard = {
        "customer_count": Customer.query.count(),
        "employee_count": Employee.query.count(),
        "menu_count": MenuItem.query.count(),
        "order_count": Order.query.count(),
        "sales_total": db.session.scalar(select(func.coalesce(func.sum(Order.total_amount), 0))),
    }

    joined_orders = (
        db.session.query(Order, Customer.name.label("customer_name"), Employee.name.label("employee_name"))
        .join(Customer, Order.customer_id == Customer.customer_id)
        .join(Employee, Order.employee_id == Employee.employee_id)
        .order_by(Order.order_no.desc())
        .all()
    )
    return render_template("home.html", dashboard=dashboard, joined_orders=joined_orders)


@app.route("/customers", methods=["GET", "POST"])
def customers():
    if request.method == "POST":
        customer = Customer(
            name=request.form["name"].strip(),
            phone_no=request.form["phone_no"].strip(),
        )
        db.session.add(customer)
        db.session.commit()
        flash("Customer added successfully.")
        return redirect(url_for("customers"))

    records = Customer.query.order_by(Customer.customer_id).all()
    return render_template("customers.html", records=records)


@app.post("/customers/<int:customer_id>/update")
def update_customer(customer_id: int):
    customer = Customer.query.get_or_404(customer_id)
    customer.name = request.form["name"].strip()
    customer.phone_no = request.form["phone_no"].strip()
    db.session.commit()
    flash("Customer updated successfully.")
    return redirect(url_for("customers"))


@app.post("/customers/<int:customer_id>/delete")
def delete_customer(customer_id: int):
    customer = Customer.query.get_or_404(customer_id)
    db.session.delete(customer)
    db.session.commit()
    flash("Customer deleted successfully.")
    return redirect(url_for("customers"))


@app.route("/employees", methods=["GET", "POST"])
def employees():
    if request.method == "POST":
        employee = Employee(name=request.form["name"].strip())
        db.session.add(employee)
        db.session.commit()
        flash("Employee added successfully.")
        return redirect(url_for("employees"))

    records = Employee.query.order_by(Employee.employee_id).all()
    return render_template("employees.html", records=records)


@app.post("/employees/<int:employee_id>/update")
def update_employee(employee_id: int):
    employee = Employee.query.get_or_404(employee_id)
    employee.name = request.form["name"].strip()
    db.session.commit()
    flash("Employee updated successfully.")
    return redirect(url_for("employees"))


@app.post("/employees/<int:employee_id>/delete")
def delete_employee(employee_id: int):
    employee = Employee.query.get_or_404(employee_id)
    db.session.delete(employee)
    db.session.commit()
    flash("Employee deleted successfully.")
    return redirect(url_for("employees"))


@app.route("/menu-items", methods=["GET", "POST"])
def menu_items():
    if request.method == "POST":
        item = MenuItem(
            name=request.form["name"].strip(),
            item_price=parse_decimal(request.form["item_price"]),
        )
        db.session.add(item)
        db.session.commit()
        flash("Menu item added successfully.")
        return redirect(url_for("menu_items"))

    records = MenuItem.query.order_by(MenuItem.item_id).all()
    return render_template("menu_items.html", records=records)


@app.post("/menu-items/<int:item_id>/update")
def update_menu_item(item_id: int):
    item = MenuItem.query.get_or_404(item_id)
    item.name = request.form["name"].strip()
    item.item_price = parse_decimal(request.form["item_price"])

    for order_item in item.order_items:
        refresh_order_total(order_item.order)

    db.session.commit()
    flash("Menu item updated successfully.")
    return redirect(url_for("menu_items"))


@app.post("/menu-items/<int:item_id>/delete")
def delete_menu_item(item_id: int):
    item = MenuItem.query.get_or_404(item_id)
    affected_orders = {order_item.order for order_item in item.order_items}
    db.session.delete(item)
    for order in affected_orders:
        refresh_order_total(order)
    db.session.commit()
    flash("Menu item deleted successfully.")
    return redirect(url_for("menu_items"))


@app.route("/orders", methods=["GET", "POST"])
def orders():
    if request.method == "POST":
        order = Order(
            order_date=parse_date(request.form["order_date"]),
            order_time=parse_time(request.form["order_time"]),
            order_status=request.form["order_status"].strip(),
            total_amount=Decimal("0.00"),
            customer_id=int(request.form["customer_id"]),
            employee_id=int(request.form["employee_id"]),
        )
        db.session.add(order)
        db.session.commit()
        flash("Order created successfully. Add items to calculate the total.")
        return redirect(url_for("orders"))

    records = (
        db.session.query(Order, Customer.name.label("customer_name"), Employee.name.label("employee_name"))
        .join(Customer, Order.customer_id == Customer.customer_id)
        .join(Employee, Order.employee_id == Employee.employee_id)
        .order_by(Order.order_no.desc())
        .all()
    )
    return render_template(
        "orders.html",
        records=records,
        customers=Customer.query.order_by(Customer.name).all(),
        employees=Employee.query.order_by(Employee.name).all(),
    )


@app.post("/orders/<int:order_no>/update")
def update_order(order_no: int):
    order = Order.query.get_or_404(order_no)
    order.order_date = parse_date(request.form["order_date"])
    order.order_time = parse_time(request.form["order_time"])
    order.order_status = request.form["order_status"].strip()
    order.customer_id = int(request.form["customer_id"])
    order.employee_id = int(request.form["employee_id"])
    db.session.commit()
    flash("Order updated successfully.")
    return redirect(url_for("orders"))


@app.post("/orders/<int:order_no>/delete")
def delete_order(order_no: int):
    order = Order.query.get_or_404(order_no)
    db.session.delete(order)
    db.session.commit()
    flash("Order deleted successfully.")
    return redirect(url_for("orders"))


@app.route("/order-items", methods=["GET", "POST"])
def order_items():
    if request.method == "POST":
        order_no = int(request.form["order_no"])
        item_id = int(request.form["item_id"])
        quantity = int(request.form["quantity"])
        order = Order.query.get_or_404(order_no)

        line = OrderItem.query.get((order_no, item_id))
        if line:
            line.quantity += quantity
        else:
            line = OrderItem(order_no=order_no, item_id=item_id, quantity=quantity)
            db.session.add(line)

        db.session.flush()
        refresh_order_total(order)
        db.session.commit()
        flash("Order item saved successfully.")
        return redirect(url_for("order_items"))

    selected_order_no = request.args.get("order_no", type=int)

    records = (
        db.session.query(
            OrderItem,
            Customer.name.label("customer_name"),
            MenuItem.name.label("item_name"),
            MenuItem.item_price.label("item_price"),
        )
        .join(Order, OrderItem.order_no == Order.order_no)
        .join(Customer, Order.customer_id == Customer.customer_id)
        .join(MenuItem, OrderItem.item_id == MenuItem.item_id)
        .order_by(OrderItem.order_no.desc(), MenuItem.name.asc())
    )

    if selected_order_no:
        records = records.filter(OrderItem.order_no == selected_order_no)

    order_choices = (
        db.session.query(
            Order.order_no,
            Order.order_date,
            Order.order_status,
            Customer.name.label("customer_name"),
        )
        .join(Customer, Order.customer_id == Customer.customer_id)
        .order_by(Order.order_no.desc())
        .all()
    )

    selected_order = None
    if selected_order_no:
        selected_order = (
            db.session.query(
                Order.order_no,
                Order.order_date,
                Order.order_time,
                Order.order_status,
                Order.total_amount,
                Customer.name.label("customer_name"),
                Employee.name.label("employee_name"),
            )
            .join(Customer, Order.customer_id == Customer.customer_id)
            .join(Employee, Order.employee_id == Employee.employee_id)
            .filter(Order.order_no == selected_order_no)
            .first()
        )

    return render_template(
        "order_items.html",
        records=records.all(),
        order_choices=order_choices,
        menu_items=MenuItem.query.order_by(MenuItem.name).all(),
        selected_order_no=selected_order_no,
        selected_order=selected_order,
    )


@app.post("/order-items/<int:order_no>/<int:item_id>/update")
def update_order_item(order_no: int, item_id: int):
    line = OrderItem.query.get_or_404((order_no, item_id))
    line.quantity = int(request.form["quantity"])
    refresh_order_total(line.order)
    db.session.commit()
    flash("Order item updated successfully.")
    return redirect(url_for("order_items"))


@app.post("/order-items/<int:order_no>/<int:item_id>/delete")
def delete_order_item(order_no: int, item_id: int):
    line = OrderItem.query.get_or_404((order_no, item_id))
    order = line.order
    db.session.delete(line)
    refresh_order_total(order)
    db.session.commit()
    flash("Order item deleted successfully.")
    return redirect(url_for("order_items"))


@app.route("/reports/order-summary")
def order_summary():
    report_rows = (
        db.session.query(
            Order.order_no,
            Order.order_date,
            Order.order_time,
            Order.order_status,
            Order.total_amount,
            Customer.name.label("customer_name"),
            Employee.name.label("employee_name"),
            MenuItem.name.label("item_name"),
            MenuItem.item_price,
            OrderItem.quantity,
        )
        .join(Customer, Order.customer_id == Customer.customer_id)
        .join(Employee, Order.employee_id == Employee.employee_id)
        .join(OrderItem, Order.order_no == OrderItem.order_no)
        .join(MenuItem, OrderItem.item_id == MenuItem.item_id)
        .order_by(Order.order_no.desc(), MenuItem.name.asc())
        .all()
    )
    return render_template("order_summary.html", report_rows=report_rows)


if __name__ == "__main__":
    app.run(debug=True)
