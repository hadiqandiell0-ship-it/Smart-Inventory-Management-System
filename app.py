from datetime import datetime
import csv
import io
from flask import Flask, render_template, request, redirect, url_for, flash, Response, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func, or_

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key-before-deployment"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///inventory.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(40), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(80), default="General")
    description = db.Column(db.Text, default="")
    quantity = db.Column(db.Integer, default=0, nullable=False)
    reorder_level = db.Column(db.Integer, default=5, nullable=False)
    cost_price = db.Column(db.Float, default=0)
    selling_price = db.Column(db.Float, default=0)
    currency = db.Column(db.String(3), default="JOD")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def stock_status(self):
        if self.quantity <= 0:
            return "out"
        if self.quantity <= self.reorder_level:
            return "low"
        return "in"


class StockMovement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"), nullable=False)
    movement_type = db.Column(db.String(20), nullable=False)  # IN / OUT / ADJUSTMENT
    quantity = db.Column(db.Integer, nullable=False)
    note = db.Column(db.String(250), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    product = db.relationship("Product", backref="movements")


class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(3), default="JOD")
    total = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    product = db.relationship("Product")


with app.app_context():
    db.create_all()


@app.context_processor
def inject_globals():
    return {"now": datetime.utcnow}


@app.route("/")
def dashboard():
    products = Product.query.order_by(Product.created_at.desc()).all()
    total_products = len(products)
    total_units = sum(p.quantity for p in products)
    low_stock = Product.query.filter(Product.quantity > 0, Product.quantity <= Product.reorder_level).count()
    out_stock = Product.query.filter(Product.quantity <= 0).count()
    inventory_value_jod = sum(p.quantity * p.cost_price for p in products if p.currency == "JOD")
    inventory_value_usd = sum(p.quantity * p.cost_price for p in products if p.currency == "USD")
    recent_movements = StockMovement.query.order_by(StockMovement.created_at.desc()).limit(7).all()
    recent_sales = Sale.query.order_by(Sale.created_at.desc()).limit(5).all()
    category_rows = db.session.query(Product.category, func.sum(Product.quantity)).group_by(Product.category).all()
    category_data = [{"label": c or "General", "value": int(v or 0)} for c, v in category_rows]
    return render_template("dashboard.html", total_products=total_products, total_units=total_units,
                           low_stock=low_stock, out_stock=out_stock, inventory_value_jod=inventory_value_jod,
                           inventory_value_usd=inventory_value_usd,
                           recent_movements=recent_movements, recent_sales=recent_sales,
                           category_data=category_data)


@app.route("/products")
def products():
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "")
    query = Product.query
    if q:
        query = query.filter(or_(Product.name.ilike(f"%{q}%"), Product.sku.ilike(f"%{q}%"),
                                 Product.category.ilike(f"%{q}%")))
    if status == "low":
        query = query.filter(Product.quantity > 0, Product.quantity <= Product.reorder_level)
    elif status == "out":
        query = query.filter(Product.quantity <= 0)
    elif status == "in":
        query = query.filter(Product.quantity > Product.reorder_level)
    items = query.order_by(Product.name.asc()).all()
    return render_template("products.html", products=items, q=q, status=status)


@app.route("/products/add", methods=["GET", "POST"])
def add_product():
    if request.method == "POST":
        try:
            p = Product(
                sku=request.form["sku"].strip(),
                name=request.form["name"].strip(),
                category=request.form.get("category", "General").strip() or "General",
                description=request.form.get("description", "").strip(),
                quantity=max(0, int(request.form.get("quantity", 0))),
                reorder_level=max(0, int(request.form.get("reorder_level", 5))),
                cost_price=max(0, float(request.form.get("cost_price", 0))),
                selling_price=max(0, float(request.form.get("selling_price", 0))),
                currency=request.form.get("currency", "JOD")
            )
            db.session.add(p)
            db.session.flush()
            if p.quantity:
                db.session.add(StockMovement(product_id=p.id, movement_type="IN", quantity=p.quantity,
                                             note="Initial stock"))
            db.session.commit()
            flash("Product added successfully.", "success")
            return redirect(url_for("products"))
        except Exception as exc:
            db.session.rollback()
            flash("Could not add product. Check that the SKU is unique and all values are valid.", "danger")
    return render_template("product_form.html", product=None)


@app.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
def edit_product(product_id):
    p = Product.query.get_or_404(product_id)
    if request.method == "POST":
        try:
            p.sku = request.form["sku"].strip()
            p.name = request.form["name"].strip()
            p.category = request.form.get("category", "General").strip() or "General"
            p.description = request.form.get("description", "").strip()
            p.reorder_level = max(0, int(request.form.get("reorder_level", 5)))
            p.cost_price = max(0, float(request.form.get("cost_price", 0)))
            p.selling_price = max(0, float(request.form.get("selling_price", 0)))
            p.currency = request.form.get("currency", "JOD")
            db.session.commit()
            flash("Product updated successfully.", "success")
            return redirect(url_for("products"))
        except Exception:
            db.session.rollback()
            flash("Could not update product. Check the SKU and entered values.", "danger")
    return render_template("product_form.html", product=p)


@app.route("/products/<int:product_id>/delete", methods=["POST"])
def delete_product(product_id):
    p = Product.query.get_or_404(product_id)
    if Sale.query.filter_by(product_id=p.id).first() or StockMovement.query.filter_by(product_id=p.id).first():
        flash("This product has transaction history and cannot be deleted. Set its stock to zero instead.", "warning")
    else:
        db.session.delete(p)
        db.session.commit()
        flash("Product deleted.", "success")
    return redirect(url_for("products"))


@app.route("/stock", methods=["GET", "POST"])
def stock():
    if request.method == "POST":
        p = Product.query.get_or_404(int(request.form["product_id"]))
        movement_type = request.form["movement_type"]
        qty = int(request.form["quantity"])
        if qty <= 0:
            flash("Quantity must be greater than zero.", "danger")
        elif movement_type == "OUT" and qty > p.quantity:
            flash("Not enough stock available for this operation.", "danger")
        else:
            p.quantity += qty if movement_type == "IN" else -qty
            db.session.add(StockMovement(product_id=p.id, movement_type=movement_type, quantity=qty,
                                         note=request.form.get("note", "").strip()))
            db.session.commit()
            flash("Stock movement recorded.", "success")
        return redirect(url_for("stock"))
    movements = StockMovement.query.order_by(StockMovement.created_at.desc()).limit(100).all()
    return render_template("stock.html", products=Product.query.order_by(Product.name).all(), movements=movements)


@app.route("/sales", methods=["GET", "POST"])
def sales():
    if request.method == "POST":
        p = Product.query.get_or_404(int(request.form["product_id"]))
        qty = int(request.form["quantity"])
        if qty <= 0:
            flash("Quantity must be greater than zero.", "danger")
        elif qty > p.quantity:
            flash("Insufficient stock. Sale was not recorded.", "danger")
        else:
            total = qty * p.selling_price
            p.quantity -= qty
            db.session.add(Sale(product_id=p.id, quantity=qty, unit_price=p.selling_price,
                                currency=p.currency, total=total))
            db.session.add(StockMovement(product_id=p.id, movement_type="OUT", quantity=qty,
                                         note="Sale"))
            db.session.commit()
            flash("Sale recorded and stock updated.", "success")
        return redirect(url_for("sales"))
    sales_list = Sale.query.order_by(Sale.created_at.desc()).limit(100).all()
    return render_template("sales.html", products=Product.query.order_by(Product.name).all(), sales=sales_list)


@app.route("/reports")
def reports():
    products = Product.query.order_by(Product.name).all()
    total_value_jod = sum(p.quantity * p.cost_price for p in products if p.currency == "JOD")
    total_value_usd = sum(p.quantity * p.cost_price for p in products if p.currency == "USD")
    sales = Sale.query.order_by(Sale.created_at.desc()).all()
    return render_template("reports.html", products=products, sales=sales,
                           total_value_jod=total_value_jod, total_value_usd=total_value_usd)


@app.route("/export/products.csv")
def export_products():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["SKU", "Name", "Category", "Quantity", "Reorder Level", "Cost Price", "Selling Price", "Currency"])
    for p in Product.query.order_by(Product.name).all():
        writer.writerow([p.sku, p.name, p.category, p.quantity, p.reorder_level, p.cost_price, p.selling_price, p.currency])
    return Response("\\ufeff" + output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=inventory_products.csv"})


@app.route("/api/summary")
def api_summary():
    return jsonify({
        "products": Product.query.count(),
        "units": db.session.query(func.sum(Product.quantity)).scalar() or 0,
        "low_stock": Product.query.filter(Product.quantity > 0, Product.quantity <= Product.reorder_level).count(),
        "out_of_stock": Product.query.filter(Product.quantity <= 0).count()
    })


if __name__ == "__main__":
    app.run(debug=True)
