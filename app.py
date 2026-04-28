from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_mysqldb import MySQL
from datetime import datetime, timedelta
from config import Config
from decimal import Decimal

app = Flask(__name__)
app.config.from_object(Config)
mysql = MySQL(app)

def get_available_spots():
    cur = mysql.connection.cursor()
    cur.execute('SELECT COUNT(*) as available FROM parking_spots WHERE is_available = TRUE')
    result = cur.fetchone()
    cur.close()
    return result['available'] if result else 0

def get_total_spots():
    cur = mysql.connection.cursor()
    cur.execute('SELECT COUNT(*) as total FROM parking_spots')
    result = cur.fetchone()
    cur.close()
    return result['total'] if result else Config.TOTAL_PARKING_SPOTS

def calculate_parking_fee(entry_time, exit_time):
    duration = exit_time - entry_time
    total_minutes = int(duration.total_seconds() / 60)
    
    if total_minutes <= Config.FREE_MINUTES:
        return 0.0, total_minutes
    
    chargeable_minutes = total_minutes - Config.FREE_MINUTES
    hours = chargeable_minutes / 60
    
    if hours < 1:
        fee = Config.HOURLY_RATE
    else:
        fee = hours * Config.HOURLY_RATE
    
    return round(fee, 2), total_minutes

@app.route('/')
def index():
    available = get_available_spots()
    total = get_total_spots()
    occupied = total - available
    
    cur = mysql.connection.cursor()
    cur.execute('''
        SELECT ve.id, ve.plate_number, ve.entry_time, ps.spot_number
        FROM vehicle_entries ve
        LEFT JOIN parking_spots ps ON ve.parking_spot_id = ps.id
        WHERE ve.exit_time IS NULL
        ORDER BY ve.entry_time DESC
    ''')
    parked_vehicles = cur.fetchall()
    cur.close()
    
    return render_template('index.html', 
                          available=available, 
                          total=total, 
                          occupied=occupied,
                          parked_vehicles=parked_vehicles)

@app.route('/entry', methods=['GET', 'POST'])
def vehicle_entry():
    if request.method == 'POST':
        plate_number = request.form['plate_number'].strip().upper()
        
        if not plate_number:
            flash('请输入车牌号！', 'error')
            return redirect(url_for('vehicle_entry'))
        
        cur = mysql.connection.cursor()
        
        cur.execute('''
            SELECT id FROM vehicle_entries 
            WHERE plate_number = %s AND exit_time IS NULL
        ''', (plate_number,))
        existing = cur.fetchone()
        
        if existing:
            flash('该车辆已在停车场内！', 'error')
            cur.close()
            return redirect(url_for('vehicle_entry'))
        
        cur.execute('''
            SELECT id, spot_number FROM parking_spots 
            WHERE is_available = TRUE 
            ORDER BY spot_number 
            LIMIT 1
        ''')
        spot = cur.fetchone()
        
        if not spot:
            flash('停车场已满！', 'error')
            cur.close()
            return redirect(url_for('vehicle_entry'))
        
        cur.execute('''
            INSERT INTO vehicle_entries (plate_number, parking_spot_id)
            VALUES (%s, %s)
        ''', (plate_number, spot['id']))
        
        cur.execute('''
            UPDATE parking_spots 
            SET is_available = FALSE 
            WHERE id = %s
        ''', (spot['id'],))
        
        mysql.connection.commit()
        cur.close()
        
        flash(f'车辆 {plate_number} 已成功入场！分配车位：{spot["spot_number"]}', 'success')
        return redirect(url_for('index'))
    
    return render_template('entry.html')

@app.route('/exit', methods=['GET', 'POST'])
def vehicle_exit():
    if request.method == 'POST':
        plate_number = request.form['plate_number'].strip().upper()
        
        if not plate_number:
            flash('请输入车牌号！', 'error')
            return redirect(url_for('vehicle_exit'))
        
        cur = mysql.connection.cursor()
        
        cur.execute('''
            SELECT ve.id, ve.plate_number, ve.entry_time, ve.parking_spot_id,
                   ps.spot_number
            FROM vehicle_entries ve
            LEFT JOIN parking_spots ps ON ve.parking_spot_id = ps.id
            WHERE ve.plate_number = %s AND ve.exit_time IS NULL
        ''', (plate_number,))
        vehicle = cur.fetchone()
        
        if not vehicle:
            flash('未找到该车辆或车辆已出场！', 'error')
            cur.close()
            return redirect(url_for('vehicle_exit'))
        
        exit_time = datetime.now()
        fee, duration = calculate_parking_fee(vehicle['entry_time'], exit_time)
        
        return render_template('payment.html',
                              vehicle=vehicle,
                              exit_time=exit_time,
                              fee=fee,
                              duration=duration,
                              hourly_rate=Config.HOURLY_RATE,
                              free_minutes=Config.FREE_MINUTES)
    
    return render_template('exit.html')

@app.route('/pay', methods=['POST'])
def pay_parking():
    vehicle_id = request.form['vehicle_id']
    exit_time = datetime.strptime(request.form['exit_time'], '%Y-%m-%d %H:%M:%S')
    fee = Decimal(request.form['fee'])
    payment_method = request.form.get('payment_method', '现金')
    
    cur = mysql.connection.cursor()
    
    cur.execute('''
        SELECT ve.id, ve.plate_number, ve.entry_time, ve.parking_spot_id,
               ps.spot_number
        FROM vehicle_entries ve
        LEFT JOIN parking_spots ps ON ve.parking_spot_id = ps.id
        WHERE ve.id = %s
    ''', (vehicle_id,))
    vehicle = cur.fetchone()
    
    duration = int((exit_time - vehicle['entry_time']).total_seconds() / 60)
    
    cur.execute('''
        UPDATE vehicle_entries 
        SET exit_time = %s, is_paid = TRUE, total_amount = %s
        WHERE id = %s
    ''', (exit_time, fee, vehicle_id))
    
    if vehicle['parking_spot_id']:
        cur.execute('''
            UPDATE parking_spots 
            SET is_available = TRUE 
            WHERE id = %s
        ''', (vehicle['parking_spot_id'],))
    
    cur.execute('''
        INSERT INTO payment_records 
        (vehicle_entry_id, plate_number, entry_time, exit_time, 
         parking_duration_minutes, hourly_rate, total_amount, payment_method)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    ''', (vehicle_id, vehicle['plate_number'], vehicle['entry_time'], 
          exit_time, duration, Config.HOURLY_RATE, fee, payment_method))
    
    mysql.connection.commit()
    cur.close()
    
    flash(f'缴费成功！车辆 {vehicle["plate_number"]} 已出场。费用：¥{fee:.2f}', 'success')
    return redirect(url_for('index'))

@app.route('/records')
def payment_records():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    offset = (page - 1) * per_page
    
    cur = mysql.connection.cursor()
    
    cur.execute('SELECT COUNT(*) as total FROM payment_records')
    total_result = cur.fetchone()
    total_records = total_result['total']
    total_pages = (total_records + per_page - 1) // per_page
    
    cur.execute('''
        SELECT id, plate_number, entry_time, exit_time, 
               parking_duration_minutes, total_amount, payment_method, payment_time
        FROM payment_records
        ORDER BY payment_time DESC
        LIMIT %s OFFSET %s
    ''', (per_page, offset))
    
    records = cur.fetchall()
    cur.close()
    
    return render_template('records.html',
                          records=records,
                          page=page,
                          total_pages=total_pages,
                          total_records=total_records)

@app.route('/spots')
def parking_spots():
    cur = mysql.connection.cursor()
    
    cur.execute('''
        SELECT ps.id, ps.spot_number, ps.spot_type, ps.is_available,
               ve.plate_number, ve.entry_time
        FROM parking_spots ps
        LEFT JOIN vehicle_entries ve ON ps.id = ve.parking_spot_id AND ve.exit_time IS NULL
        ORDER BY ps.spot_number
    ''')
    
    spots = cur.fetchall()
    cur.close()
    
    available_count = sum(1 for spot in spots if spot['is_available'])
    total_count = len(spots)
    
    return render_template('spots.html',
                          spots=spots,
                          available_count=available_count,
                          total_count=total_count)

@app.route('/api/availability')
def api_availability():
    available = get_available_spots()
    total = get_total_spots()
    return jsonify({
        'available': available,
        'total': total,
        'occupied': total - available
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
