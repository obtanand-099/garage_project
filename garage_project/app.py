from flask import Flask, render_template, request, redirect, url_for, flash, session
from functools import wraps
from database.db_connection import get_db_connection
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

def renumber_table(table_name):
    conn = get_db_connection()
    if conn and conn.is_connected():
        cursor = conn.cursor()
        try:
            cursor.execute("SET @count = 0")
            cursor.execute(f"UPDATE {table_name} SET id = @count:= @count + 1")
            cursor.execute(f"ALTER TABLE {table_name} AUTO_INCREMENT = 1")
            conn.commit()
        except:
            pass
        finally:
            cursor.close()
            conn.close()

@app.before_request
def require_login():
    allowed_routes = ['login', 'static']
    if request.endpoint not in allowed_routes and 'worker_id' not in session:
        return redirect(url_for('login'))

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        if conn and conn.is_connected():
            cursor = conn.cursor(dictionary=True)
            try:
                cursor.execute("SELECT * FROM worker WHERE username=%s AND password=%s", (username, password))
                worker = cursor.fetchone()
                if worker:
                    session['worker_id'] = worker['id']
                    session['username'] = worker['username']
                    session['role'] = worker.get('role', 'worker')
                    flash('Logged in successfully!', 'success')
                    return redirect(url_for('dashboard'))
                else:
                    flash('Invalid username or password.', 'danger')
            except Exception as e:
                flash(f'Database query error: {e}', 'danger')
            finally:
                cursor.close()
                conn.close()
        else:
            flash('Database Connection Failed! Please check your credentials in config.py', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

@app.route('/')
def dashboard():
    conn = get_db_connection()
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        counts = {}
        try:
            cursor.execute("SELECT COUNT(*) as c FROM customer")
            counts['customers'] = cursor.fetchone()['c']
            
            cursor.execute("SELECT COUNT(*) as c FROM vehicle")
            counts['vehicles'] = cursor.fetchone()['c']
            
            cursor.execute("SELECT COUNT(*) as c FROM invoice")
            counts['invoices'] = cursor.fetchone()['c']
            
            cursor.execute("SELECT COUNT(*) as c FROM resalecar")
            counts['resale_total'] = cursor.fetchone()['c']
            
            cursor.execute("SELECT COUNT(*) as c FROM resalecar WHERE status='Sold'")
            counts['resale_sold'] = cursor.fetchone()['c']
            
            cursor.execute("SELECT COUNT(*) as c FROM resalecar WHERE status='Available'")
            counts['resale_available'] = cursor.fetchone()['c']
            
        except Exception as e:
            flash(f"Error fetching dashboard data: {e}", "danger")
        finally:
            cursor.close()
            conn.close()
        return render_template('dashboard.html', counts=counts)
    else:
        flash("Database connection failed. Please check your config.", "danger")
        return render_template('dashboard.html', counts={})

# ================= CUSTOMER ROUTES =================

@app.route('/customers')
def customer_list():
    conn = get_db_connection()
    search = request.args.get('search', '')
    customers = []
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        try:
            if search:
                query = "SELECT * FROM customer WHERE name LIKE %s OR phone LIKE %s"
                cursor.execute(query, (f"%{search}%", f"%{search}%"))
            else:
                cursor.execute("SELECT * FROM customer")
            customers = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()
    return render_template('customer_list.html', customers=customers, search=search)

@app.route('/customers/add', methods=['GET', 'POST'])
def customer_add():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        address = request.form['address']
        
        conn = get_db_connection()
        if conn and conn.is_connected():
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO customer (name, phone, address) VALUES (%s, %s, %s)", (name, phone, address))
                conn.commit()
                flash('Customer added successfully!', 'success')
                return redirect(url_for('customer_list'))
            except Exception as e:
                flash(f'Error: {e}', 'danger')
            finally:
                cursor.close()
                conn.close()
    return render_template('customer_form.html', customer=None)

@app.route('/customers/edit/<int:id>', methods=['GET', 'POST'])
def customer_edit(id):
    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        address = request.form['address']
        
        if conn and conn.is_connected():
            cursor = conn.cursor()
            try:
                cursor.execute("UPDATE customer SET name=%s, phone=%s, address=%s WHERE id=%s", (name, phone, address, id))
                conn.commit()
                flash('Customer updated successfully!', 'success')
                return redirect(url_for('customer_list'))
            except Exception as e:
                flash(f'Error: {e}', 'danger')
            finally:
                cursor.close()
                conn.close()
    else:
        customer = None
        if conn and conn.is_connected():
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM customer WHERE id=%s", (id,))
            customer = cursor.fetchone()
            cursor.close()
            conn.close()
        return render_template('customer_form.html', customer=customer)

@app.route('/customers/delete/<int:id>', methods=['POST'])
@admin_required
def customer_delete(id):
    conn = get_db_connection()
    if conn and conn.is_connected():
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM customer WHERE id=%s", (id,))
            conn.commit()
        except Exception as e:
            flash(f'Error: {e}', 'danger')
        finally:
            cursor.close()
            conn.close()
            
    renumber_table('customer')
    flash('Customer deleted successfully!', 'success')
    return redirect(url_for('customer_list'))

# ================= VEHICLE ROUTES =================

@app.route('/vehicles')
def vehicle_list():
    conn = get_db_connection()
    search = request.args.get('search', '')
    vehicles = []
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT v.*, c.name as customer_name 
                FROM vehicle v 
                JOIN customer c ON v.customer_id = c.id
            """
            if search:
                query += " WHERE v.vehicle_number LIKE %s OR c.name LIKE %s"
                cursor.execute(query, (f"%{search}%", f"%{search}%"))
            else:
                cursor.execute(query)
            vehicles = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()
    return render_template('vehicle_list.html', vehicles=vehicles, search=search)

@app.route('/vehicles/add', methods=['GET', 'POST'])
def vehicle_add():
    conn = get_db_connection()
    customers = []
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name FROM customer")
        customers = cursor.fetchall()

    if request.method == 'POST':
        customer_id = request.form['customer_id']
        vehicle_number = request.form['vehicle_number']
        brand = request.form['brand']
        model = request.form['model']
        fuel_type = request.form['fuel_type']
        year = request.form['year']
        
        if conn and conn.is_connected():
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO vehicle (customer_id, vehicle_number, brand, model, fuel_type, year) VALUES (%s, %s, %s, %s, %s, %s)", 
                               (customer_id, vehicle_number, brand, model, fuel_type, year))
                conn.commit()
                flash('Vehicle added successfully!', 'success')
                return redirect(url_for('vehicle_list'))
            except Exception as e:
                flash(f'Error: {e}', 'danger')
            finally:
                cursor.close()
                conn.close()
    else:
        if conn and conn.is_connected(): conn.close()
        
    return render_template('vehicle_form.html', vehicle=None, customers=customers)

@app.route('/vehicles/edit/<int:id>', methods=['GET', 'POST'])
def vehicle_edit(id):
    conn = get_db_connection()
    customers = []
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name FROM customer")
        customers = cursor.fetchall()

    if request.method == 'POST':
        customer_id = request.form['customer_id']
        vehicle_number = request.form['vehicle_number']
        brand = request.form['brand']
        model = request.form['model']
        fuel_type = request.form['fuel_type']
        year = request.form['year']
        
        if conn and conn.is_connected():
            cursor = conn.cursor()
            try:
                cursor.execute("UPDATE vehicle SET customer_id=%s, vehicle_number=%s, brand=%s, model=%s, fuel_type=%s, year=%s WHERE id=%s", 
                               (customer_id, vehicle_number, brand, model, fuel_type, year, id))
                conn.commit()
                flash('Vehicle updated successfully!', 'success')
                return redirect(url_for('vehicle_list'))
            except Exception as e:
                flash(f'Error: {e}', 'danger')
            finally:
                cursor.close()
                conn.close()
    
    vehicle = None
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM vehicle WHERE id=%s", (id,))
        vehicle = cursor.fetchone()
        cursor.close()
        conn.close()
        
    return render_template('vehicle_form.html', vehicle=vehicle, customers=customers)

@app.route('/vehicles/delete/<int:id>', methods=['POST'])
@admin_required
def vehicle_delete(id):
    conn = get_db_connection()
    if conn and conn.is_connected():
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM vehicle WHERE id=%s", (id,))
            conn.commit()
        except Exception as e:
            flash(f'Error: {e}', 'danger')
        finally:
            cursor.close()
            conn.close()
            
    renumber_table('vehicle')
    flash('Vehicle deleted successfully!', 'success')
    return redirect(url_for('vehicle_list'))

# ================= INVOICE ROUTES =================

@app.route('/invoices')
def invoice_list():
    conn = get_db_connection()
    search = request.args.get('search', '')
    invoices = []
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT i.*, c.name as customer_name, v.vehicle_number 
                FROM invoice i
                JOIN customer c ON i.customer_id = c.id
                JOIN vehicle v ON i.vehicle_id = v.id
            """
            if search:
                query += " WHERE c.name LIKE %s OR v.vehicle_number LIKE %s"
                cursor.execute(query, (f"%{search}%", f"%{search}%"))
            else:
                cursor.execute(query)
            invoices = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()
    return render_template('invoice_list.html', invoices=invoices, search=search)

@app.route('/invoices/add', methods=['GET', 'POST'])
def invoice_add():
    conn = get_db_connection()
    customers = []
    vehicles = []
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name FROM customer")
        customers = cursor.fetchall()
        cursor.execute("SELECT id, vehicle_number, customer_id FROM vehicle")
        vehicles = cursor.fetchall()
        
    if request.method == 'POST':
        customer_id = request.form['customer_id']
        vehicle_id = request.form['vehicle_id']
        service_date = request.form['service_date']
        service_type = request.form['service_type']
        labour_charge = float(request.form['labour_charge'])
        parts_charge = float(request.form['parts_charge'])
        payment_status = request.form['payment_status']
        
        total_amount = labour_charge + parts_charge
        
        if conn and conn.is_connected():
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    INSERT INTO invoice (customer_id, vehicle_id, service_date, service_type, labour_charge, parts_charge, total_amount, payment_status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (customer_id, vehicle_id, service_date, service_type, labour_charge, parts_charge, total_amount, payment_status))
                conn.commit()
                flash('Invoice created successfully!', 'success')
                return redirect(url_for('invoice_list'))
            except Exception as e:
                flash(f'Error: {e}', 'danger')
            finally:
                cursor.close()
                conn.close()
    else:
        if conn and conn.is_connected(): conn.close()
        
    return render_template('invoice_form.html', invoice=None, customers=customers, vehicles=vehicles)

@app.route('/invoices/edit/<int:id>', methods=['GET', 'POST'])
def invoice_edit(id):
    conn = get_db_connection()
    customers = []
    vehicles = []
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name FROM customer")
        customers = cursor.fetchall()
        cursor.execute("SELECT id, vehicle_number, customer_id FROM vehicle")
        vehicles = cursor.fetchall()

    if request.method == 'POST':
        customer_id = request.form['customer_id']
        vehicle_id = request.form['vehicle_id']
        service_date = request.form['service_date']
        service_type = request.form['service_type']
        labour_charge = float(request.form['labour_charge'])
        parts_charge = float(request.form['parts_charge'])
        payment_status = request.form['payment_status']
        
        total_amount = labour_charge + parts_charge
        
        if conn and conn.is_connected():
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    UPDATE invoice SET customer_id=%s, vehicle_id=%s, service_date=%s, service_type=%s, 
                    labour_charge=%s, parts_charge=%s, total_amount=%s, payment_status=%s WHERE id=%s
                """, (customer_id, vehicle_id, service_date, service_type, labour_charge, parts_charge, total_amount, payment_status, id))
                conn.commit()
                flash('Invoice updated successfully!', 'success')
                return redirect(url_for('invoice_list'))
            except Exception as e:
                flash(f'Error: {e}', 'danger')
            finally:
                cursor.close()
                conn.close()
    
    invoice = None
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM invoice WHERE id=%s", (id,))
        invoice = cursor.fetchone()
        cursor.close()
        conn.close()
        
    return render_template('invoice_form.html', invoice=invoice, customers=customers, vehicles=vehicles)

@app.route('/invoices/delete/<int:id>', methods=['POST'])
@admin_required
def invoice_delete(id):
    conn = get_db_connection()
    if conn and conn.is_connected():
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM invoice WHERE id=%s", (id,))
            conn.commit()
        except Exception as e:
            flash(f'Error: {e}', 'danger')
        finally:
            cursor.close()
            conn.close()
            
    renumber_table('invoice')
    flash('Invoice deleted successfully!', 'success')
    return redirect(url_for('invoice_list'))

@app.route('/invoices/print/<int:id>')
def invoice_print(id):
    conn = get_db_connection()
    invoice_data = None
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT i.*, c.name as customer_name, c.phone as customer_phone, c.address as customer_address, 
                       v.vehicle_number, v.brand, v.model
                FROM invoice i
                JOIN customer c ON i.customer_id = c.id
                JOIN vehicle v ON i.vehicle_id = v.id
                WHERE i.id = %s
            """
            cursor.execute(query, (id,))
            invoice_data = cursor.fetchone()
        finally:
            cursor.close()
            conn.close()
            
    if not invoice_data:
        flash("Invoice not found.", "danger")
        return redirect(url_for('invoice_list'))
        
    # Calculate subtotal, gst and total to match the styling
    # Assuming total_amount in DB is the Grand Total (inclusive or exclusive)
    # Let's say Subtotal = total_amount
    # GST = total_amount * 0.18
    # Grand Total = Subtotal + GST
    
    subtotal_v = float(invoice_data['total_amount'])
    gst_v = round(subtotal_v * 0.18, 2)
    grand_total_v = round(subtotal_v + gst_v, 2)
        
    return render_template('invoice_print.html', invoice=invoice_data, subtotal=subtotal_v, gst=gst_v, grand_total=grand_total_v)



# ================= RESALE CAR ROUTES =================

@app.route('/resalecars')
def resalecar_list():
    conn = get_db_connection()
    search = request.args.get('search', '')
    resalecars = []
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        try:
            if search:
                query = "SELECT * FROM resalecar WHERE car_name LIKE %s OR registration_number LIKE %s"
                cursor.execute(query, (f"%{search}%", f"%{search}%"))
            else:
                cursor.execute("SELECT * FROM resalecar")
            resalecars = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()
    return render_template('resalecar_list.html', resalecars=resalecars, search=search)

@app.route('/resalecars/add', methods=['GET', 'POST'])
def resalecar_add():
    if request.method == 'POST':
        car_name = request.form['car_name']
        registration_number = request.form['registration_number']
        purchase_price = float(request.form['purchase_price'])
        repair_cost = float(request.form['repair_cost'])
        selling_price = float(request.form['selling_price'])
        status = request.form['status']
        
        profit = selling_price - (purchase_price + repair_cost)
        
        conn = get_db_connection()
        if conn and conn.is_connected():
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    INSERT INTO resalecar (car_name, registration_number, purchase_price, repair_cost, selling_price, profit, status) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (car_name, registration_number, purchase_price, repair_cost, selling_price, profit, status))
                conn.commit()
                flash('Resale car added successfully!', 'success')
                return redirect(url_for('resalecar_list'))
            except Exception as e:
                flash(f'Error: {e}', 'danger')
            finally:
                cursor.close()
                conn.close()
    return render_template('resalecar_form.html', resalecar=None)

@app.route('/resalecars/edit/<int:id>', methods=['GET', 'POST'])
def resalecar_edit(id):
    conn = get_db_connection()
    if request.method == 'POST':
        car_name = request.form['car_name']
        registration_number = request.form['registration_number']
        purchase_price = float(request.form['purchase_price'])
        repair_cost = float(request.form['repair_cost'])
        selling_price = float(request.form['selling_price'])
        status = request.form['status']
        
        profit = selling_price - (purchase_price + repair_cost)
        
        if conn and conn.is_connected():
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    UPDATE resalecar SET car_name=%s, registration_number=%s, purchase_price=%s, 
                    repair_cost=%s, selling_price=%s, profit=%s, status=%s WHERE id=%s
                """, (car_name, registration_number, purchase_price, repair_cost, selling_price, profit, status, id))
                conn.commit()
                flash('Resale car updated successfully!', 'success')
                return redirect(url_for('resalecar_list'))
            except Exception as e:
                flash(f'Error: {e}', 'danger')
            finally:
                cursor.close()
                conn.close()
    
    resalecar = None
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM resalecar WHERE id=%s", (id,))
        resalecar = cursor.fetchone()
        cursor.close()
        conn.close()
        
    return render_template('resalecar_form.html', resalecar=resalecar)

@app.route('/resalecars/delete/<int:id>', methods=['POST'])
@admin_required
def resalecar_delete(id):
    conn = get_db_connection()
    if conn and conn.is_connected():
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM resalecar WHERE id=%s", (id,))
            conn.commit()
        except Exception as e:
            flash(f'Error: {e}', 'danger')
        finally:
            cursor.close()
            conn.close()
            
    renumber_table('resalecar')
    flash('Resale car deleted successfully!', 'success')
    return redirect(url_for('resalecar_list'))

# ================= WORKER / ADMIN ROUTES =================

@app.route('/workers')
@admin_required
def worker_list():
    conn = get_db_connection()
    workers = []
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT id, username, password, role FROM worker")
            workers = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()
    return render_template('worker_list.html', workers=workers)

@app.route('/workers/add', methods=['GET', 'POST'])
@admin_required
def worker_add():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        conn = get_db_connection()
        if conn and conn.is_connected():
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO worker (username, password, role) VALUES (%s, %s, %s)", (username, password, role))
                conn.commit()
                flash('Worker allocated successfully!', 'success')
                return redirect(url_for('worker_list'))
            except Exception as e:
                flash(f'Error adding worker (Username may exist): {e}', 'danger')
            finally:
                cursor.close()
                conn.close()
    return render_template('worker_form.html', worker=None)

@app.route('/workers/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def worker_edit(id):
    conn = get_db_connection()
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        if conn and conn.is_connected():
            cursor = conn.cursor()
            try:
                cursor.execute("UPDATE worker SET username=%s, password=%s, role=%s WHERE id=%s", (username, password, role, id))
                conn.commit()
                flash('Worker updated successfully!', 'success')
                return redirect(url_for('worker_list'))
            except Exception as e:
                flash(f'Error updating worker: {e}', 'danger')
            finally:
                cursor.close()
                conn.close()
                
    worker = None
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, username, password, role FROM worker WHERE id=%s", (id,))
        worker = cursor.fetchone()
        cursor.close()
        conn.close()
    return render_template('worker_form.html', worker=worker)

@app.route('/workers/delete/<int:id>', methods=['POST'])
@admin_required
def worker_delete(id):
    if id == session.get('worker_id'):
        flash("You cannot delete yourself while logged in!", "danger")
        return redirect(url_for('worker_list'))
        
    conn = get_db_connection()
    if conn and conn.is_connected():
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM worker WHERE id=%s", (id,))
            conn.commit()
        except Exception as e:
            flash(f'Error compiling delete: {e}', 'danger')
        finally:
            cursor.close()
            conn.close()
            
    renumber_table('worker')
    flash('Worker deleted successfully!', 'success')
    return redirect(url_for('worker_list'))


@app.route('/invoices/pdf/<int:id>')
def invoice_pdf(id):
    from xhtml2pdf import pisa
    import io
    
    conn = get_db_connection()
    invoice_data = None
    if conn and conn.is_connected():
        cursor = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT i.*, c.name as customer_name, c.phone as customer_phone, c.address as customer_address, 
                       v.vehicle_number, v.brand, v.model
                FROM invoice i
                JOIN customer c ON i.customer_id = c.id
                JOIN vehicle v ON i.vehicle_id = v.id
                WHERE i.id = %s
            """
            cursor.execute(query, (id,))
            invoice_data = cursor.fetchone()
        finally:
            cursor.close()
            conn.close()
            
    if not invoice_data:
        flash("Invoice not found.", "danger")
        return redirect(url_for('invoice_list'))
        
    subtotal_v = float(invoice_data['total_amount'])
    gst_v = round(subtotal_v * 0.18, 2)
    grand_total_v = round(subtotal_v + gst_v, 2)
    
    rendered = render_template('invoice_print.html', invoice=invoice_data, subtotal=subtotal_v, gst=gst_v, grand_total=grand_total_v)
    
    pdf_buffer = io.BytesIO()
    pisa_status = pisa.CreatePDF(rendered, dest=pdf_buffer)
    
    if pisa_status.err:
        return "Error generating PDF", 500
        
    pdf_buffer.seek(0)
    from flask import send_file
    return send_file(pdf_buffer, as_attachment=True, download_name=f"Invoice_{id}.pdf", mimetype='application/pdf')


if __name__ == '__main__':
    app.run(debug=True)
