from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import json
import os
import time
from datetime import datetime
from fpdf import FPDF

app = Flask(__name__, static_url_path='', static_folder='.')
CORS(app)

DB_FILE = 'database.json'
DRONE_TELEMETRY = {} 

DEFAULT_SETTINGS = {
    'price_analysis': 150000,
    'price_spraying': 100000,
    'price_monitoring': 50000,
    'subscription_price': 500000,
    'subscription_active': True,
    'subscription_features': ["Cheksiz Monitoring", "20% Chegirma", "Shaxsiy menejer"]
}

def load_db():
    if not os.path.exists(DB_FILE):
        data = {'orders': [], 'users': [], 'drones': [], 'settings': DEFAULT_SETTINGS}
    else:
        with open(DB_FILE, 'r') as f:
            data = json.load(f)
            if 'drones' not in data: data['drones'] = []
            if 'settings' not in data: data['settings'] = DEFAULT_SETTINGS
            else:
                if 'subscription_active' not in data['settings']:
                    data['settings']['subscription_active'] = True
    
    admin_exists = any(u['role'] == 'admin' for u in data['users'])
    if not admin_exists:
        default_admin = {'id': 1, 'fullname': 'Bosh Administrator', 'phone': '+998901234567', 'password': 'admin123', 'role': 'admin'}
        data['users'].append(default_admin)
        save_db(data)
    return data

def save_db(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=4)

# --- WEB SERVER ---
@app.route('/')
def index(): return send_from_directory('.', 'index.html')
@app.route('/profile.html')
def profile(): return send_from_directory('.', 'profile.html')
@app.route('/<path:path>')
def serve_static(path): return send_from_directory('.', path)

# --- TELEMETRY API ---
@app.route('/api/telemetry', methods=['POST'])
def receive_telemetry():
    data = request.json
    drone_id = str(data.get('drone_id'))
    
    DRONE_TELEMETRY[drone_id] = {
        'lat': data.get('lat'),
        'lng': data.get('lng'),
        'alt': data.get('alt'),
        'speed': data.get('speed'),
        'battery': data.get('battery'),
        'status': data.get('status'),
        'sensors': data.get('sensors', {}),
        'last_update': time.time()
    }
    return jsonify({'status': 'ok'})

@app.route('/api/telemetry/<int:drone_id>', methods=['GET'])
def get_telemetry(drone_id):
    drone_id = str(drone_id)
    if drone_id in DRONE_TELEMETRY:
        return jsonify(DRONE_TELEMETRY[drone_id])
    else:
        return jsonify({'status': 'offline', 'message': 'Dron aloqada emas'})

# --- AUTH & USERS ---
@app.route('/api/auth/signup', methods=['POST'])
def signup():
    data = request.json
    db = load_db()
    for user in db['users']:
        if user['phone'] == data['phone']: return jsonify({'error': 'Band'}), 400
    new_user = {'id': int(time.time()), 'fullname': data.get('fullname'), 'phone': data.get('phone'), 'password': data.get('password'), 'role': data.get('role')}
    db['users'].append(new_user)
    save_db(db)
    return jsonify({'message': 'OK', 'user': new_user}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    db = load_db()
    for user in db['users']:
        if user['phone'] == data['phone'] and user['password'] == data['password']: return jsonify({'message': 'OK', 'user': user}), 200
    return jsonify({'error': 'Xato'}), 401

@app.route('/api/users', methods=['GET', 'POST'])
def manage_users():
    db = load_db()
    if request.method == 'GET':
        role = request.args.get('role')
        return jsonify([u for u in db['users'] if u['role'] == role] if role else db['users'])
    if request.method == 'POST':
        data = request.json
        new_user = {'id': int(time.time()), 'fullname': data.get('fullname'), 'phone': data.get('phone'), 'password': data.get('password'), 'role': data.get('role', 'operator')}
        db['users'].append(new_user)
        save_db(db)
        return jsonify({'message': 'OK', 'user': new_user})

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    db = load_db()
    db['users'] = [u for u in db['users'] if u['id'] != user_id]
    save_db(db)
    return jsonify({'message': 'Deleted'})

# --- SETTINGS ---
@app.route('/api/settings', methods=['GET', 'POST'])
def settings():
    db = load_db()
    if request.method == 'GET': return jsonify(db['settings'])
    if request.method == 'POST':
        db['settings'].update(request.json)
        save_db(db)
        return jsonify({'message': 'Saved'})

# --- DRONES ---
@app.route('/api/drones', methods=['GET', 'POST'])
def drones():
    db = load_db()
    if request.method == 'GET': return jsonify(db['drones'])
    if request.method == 'POST':
        data = request.json
        new_drone = {'id': int(time.time()), 'name': data.get('name'), 'model': data.get('model'), 'has_ai': data.get('has_ai', False), 'status': 'active', 'location': 'Bazada'}
        db['drones'].append(new_drone)
        save_db(db)
        return jsonify({'message': 'Added'})

@app.route('/api/drones/<int:drone_id>', methods=['DELETE'])
def delete_drone(drone_id):
    db = load_db()
    db['drones'] = [d for d in db['drones'] if d['id'] != drone_id]
    save_db(db)
    return jsonify({'message': 'Deleted'})

# --- ORDERS ---
@app.route('/api/stats', methods=['GET'])
def stats():
    db = load_db()
    orders = db['orders']
    revenue = sum([float(str(o['price']).replace(',', '').replace(' ', '')) for o in orders if o['status'] == 'completed'])
    return jsonify({'total_orders': len(orders), 'revenue': revenue, 'operators': len([u for u in db['users'] if u['role'] == 'operator']), 'total_drones': len(db['drones'])})

@app.route('/api/orders', methods=['GET', 'POST'])
def orders():
    db = load_db()
    if request.method == 'GET': return jsonify(db['orders'])
    if request.method == 'POST':
        data = request.json
        new_order = {'id': int(time.time()), 'fullname': data.get('fullname'), 'phone': data.get('phone'), 'service': data.get('service'), 'area': data.get('area'), 'price': data.get('price'), 'coordinates': data.get('coordinates'), 'status': 'pending', 'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        db['orders'].append(new_order)
        save_db(db)
        return jsonify({'message': 'OK', 'order_id': new_order['id']}), 201

@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
def update_order(order_id):
    data = request.json
    db = load_db()
    for order in db['orders']:
        if order['id'] == order_id:
            order['status'] = data.get('status')
            if 'report' in data: order['report'] = data['report']
            save_db(db)
            return jsonify({'message': 'Updated'})
    return jsonify({'error': 'Not found'}), 404

@app.route('/api/orders/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    db = load_db()
    db['orders'] = [o for o in db['orders'] if o['id'] != order_id]
    save_db(db)
    return jsonify({'message': 'Deleted'})

# --- REAL AI ANALYSIS ---
@app.route('/api/ai/analyze', methods=['POST'])
def analyze():
    data = request.json
    drone_id = str(data.get('drone_id'))
    
    if drone_id not in DRONE_TELEMETRY:
        return jsonify({'error': 'Dron ma\'lumotlari topilmadi. Dron uchmayapti.'}), 400
        
    telemetry = DRONE_TELEMETRY[drone_id]
    sensors = telemetry.get('sensors', {})
    
    moisture = sensors.get('moisture', 0)
    nitrogen = sensors.get('nitrogen', 0)
    temp = sensors.get('temperature', 0)
    
    recommendation = ""
    issues = []
    
    # Agar namlik 0 bo'lsa, demak kamera yashil narsani ko'rmayapti
    if moisture < 5:
        issues.append("O'simlik aniqlanmadi")
        recommendation = "Kamera maydonga qaratilmagan yoki ekin yo'q. Iltimos, dronni ekin ustiga olib boring."
    else:
        if moisture < 30:
            issues.append("Tuproq namligi past")
            recommendation += "Sug'orish tavsiya etiladi. "
        elif moisture > 80:
            recommendation += "Namlik juda yuqori. "
            
        if nitrogen > 40:
            recommendation += "O'simlik rivojlanishi a'lo darajada! "
        else:
            recommendation += "O'g'itlash kerak bo'lishi mumkin. "

    return jsonify({
        'soil_moisture': f"{moisture}%",
        'nitrogen_level': f"{nitrogen} mg/kg",
        'temperature': f"{temp} C",
        'recommendation': recommendation,
        'issues': issues
    })

@app.route('/api/reports/<int:order_id>/pdf', methods=['GET'])
def pdf(order_id):
    db = load_db()
    order = next((o for o in db['orders'] if o['id'] == order_id), None)
    if not order: return "Not found", 404
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Hisobot #{order['id']}", ln=1, align='C')
    pdf.cell(200, 10, txt=f"Fermer: {order['fullname']}", ln=1)
    if order.get('report'): pdf.multi_cell(0, 10, txt=order['report'].encode('latin-1', 'replace').decode('latin-1'))
    filename = f"report_{order_id}.pdf"
    pdf.output(filename)
    return send_file(filename, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
