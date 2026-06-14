from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# ==========================
# Database Configuration
# ==========================
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lifezen.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==========================
# Database Models
# ==========================

class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    cost_price = db.Column(db.Float, nullable=False)
    selling_price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    customer_name = db.Column(db.String(100))

    product_name = db.Column(db.String(100))

    quantity = db.Column(db.Integer)

    total_cost = db.Column(db.Float)

    total_sales = db.Column(db.Float)

    profit = db.Column(db.Float)

    delivery_status = db.Column(
        db.String(50),
        default='Pending'
    )


# ==========================
# Dashboard
# ==========================

@app.route('/')
def dashboard():

    total_customers = Customer.query.count()
    total_products = Product.query.count()
    total_orders = Order.query.count()

    return render_template(
        'dashboard.html',
        total_customers=total_customers,
        total_products=total_products,
        total_orders=total_orders
    )


# ==========================
# Customers
# ==========================

@app.route('/customers')
def customers():

    customers = Customer.query.all()

    return render_template(
        'customers.html',
        customers=customers
    )


@app.route('/add_customer', methods=['GET', 'POST'])
def add_customer():

    if request.method == 'POST':

        customer = Customer(
            name=request.form['name'],
            phone=request.form['phone'],
            address=request.form['address']
        )

        db.session.add(customer)
        db.session.commit()

        return redirect('/customers')

    return render_template('add_customer.html')


@app.route('/delete_customer/<int:id>')
def delete_customer(id):

    customer = Customer.query.get_or_404(id)

    db.session.delete(customer)
    db.session.commit()

    return redirect('/customers')


# ==========================
# Products
# ==========================

# ==========================
# Products
# ==========================

@app.route('/products')
def products():

    search = request.args.get('search', '')

    if search:
        products = Product.query.filter(
            Product.name.contains(search)
        ).all()
    else:
        products = Product.query.all()

    return render_template(
        'products.html',
        products=products
    )


@app.route('/add_order', methods=['GET', 'POST'])
def add_order():

    products = Product.query.all()

    if request.method == 'POST':

        customer = request.form['customer']
        phone = request.form['phone']
        address = request.form['address']

        # Save customer automatically if not already exists
        existing_customer = Customer.query.filter_by(
            name=customer
        ).first()

        if not existing_customer:

            new_customer = Customer(
                name=customer,
                phone=phone,
                address=address
            )

            db.session.add(new_customer)

        product_id = int(request.form['product'])
        quantity = int(request.form['quantity'])

        product = db.session.get(Product, product_id)

        if not product:
            return "Product not found!"

        if quantity <= 0:
            return "Quantity must be greater than 0!"

        if quantity > product.stock:
            return f"Only {product.stock} items available in stock!"

        total_cost = product.cost_price * quantity
        total_sales = product.selling_price * quantity
        profit = total_sales - total_cost

        # Reduce stock
        product.stock -= quantity

        # Create order
        order = Order(
            customer_name=customer,
            product_name=product.name,
            quantity=quantity,
            total_cost=total_cost,
            total_sales=total_sales,
            profit=profit,
            delivery_status='Pending'
        )

        db.session.add(order)

        db.session.commit()

        return redirect(url_for('orders'))

    return render_template(
        'add_order.html',
        products=products
    )

@app.route('/orders')
def orders():

    orders = Order.query.all()

    return render_template(
        'orders.html',
        orders=orders
    )

@app.route('/add_product', methods=['GET', 'POST'])
def add_product():

    if request.method == 'POST':

        product = Product(
            name=request.form['name'],
            cost_price=float(request.form['cost_price']),
            selling_price=float(request.form['selling_price']),
            stock=int(request.form['stock'])
        )

        db.session.add(product)
        db.session.commit()

        return redirect('/products')

    return render_template('add_product.html')

@app.route('/delete_product/<int:id>')
def delete_product(id):

    product = Product.query.get_or_404(id)

    db.session.delete(product)

    db.session.commit()

    return redirect('/products')

@app.route('/deliver_order/<int:id>')
def deliver_order(id):

    order = Order.query.get_or_404(id)

    order.delivery_status = 'Delivered'

    db.session.commit()

    return redirect('/orders')

@app.route('/delete_order/<int:id>')
def delete_order(id):

    order = Order.query.get_or_404(id)

    db.session.delete(order)

    db.session.commit()

    return redirect('/orders')

if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    print(app.url_map)

    app.run(
        host='127.0.0.1',
        port=5000,
        debug=True,
        use_reloader=False
    )

