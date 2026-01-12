import os
import time
import random
import threading
import uuid
from datetime import datetime
from flask import Flask, send_from_directory, jsonify, request
from flask_socketio import SocketIO, emit
import socketio as sio_module

app = Flask(__name__, static_folder='../frontend', static_url_path='')
app.config['SECRET_KEY'] = 'rsu-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

# RSU Configuration
RSU_ID = str(uuid.uuid4())
RSU_NAME = os.environ.get('RSU_NAME', 'RSU-Unknown')
LOCAL_SERVER_URL = os.environ.get('LOCAL_SERVER_URL', 'http://local-server-1:5001')

# State management
rsu_state = {
    'name': RSU_NAME,
    'rsu_id': RSU_ID,
    'connected_to_local': False,
    'vehicles': {},  # vehicle_id -> vehicle_data
    'total_data_collected': 0,
    'status': 'idle',  # idle, collecting, transmitting
    'local_server_url': LOCAL_SERVER_URL,
    'optimal_routes': {}  # vehicle_id -> route_data
}

logs = []

# Socket.IO client for connecting to local server
sio_client = sio_module.Client()

def add_log(message, level='info'):
    timestamp = datetime.now().strftime('%H:%M:%S')
    log_entry = {
        'message': message,
        'level': level,
        'timestamp': timestamp
    }
    logs.insert(0, log_entry)
    if len(logs) > 100:
        logs.pop()
    
    # Broadcast to all connected frontends
    socketio.emit('log_update', log_entry)
    print(f"[{timestamp}] [{level.upper()}] {message}")

# Vehicle simulation
def simulate_vehicle(vehicle_id):
    """Simulate a single vehicle generating data"""
    vehicle_data = {
        'vehicle_id': vehicle_id,
        'speed': round(random.uniform(20, 120), 2),
        'location': {
            'lat': round(random.uniform(37.7, 37.8), 6),
            'lon': round(random.uniform(-122.5, -122.4), 6)
        },
        'battery_level': round(random.uniform(20, 100), 2),
        'traffic_density': random.choice(['low', 'medium', 'high']),
        'timestamp': datetime.now().isoformat(),
        'route_efficiency': round(random.uniform(0.6, 0.95), 3)
    }
    return vehicle_data

def collect_vehicle_data():
    """Continuously collect data from simulated vehicles"""
    vehicle_count = random.randint(5, 15)
    
    for i in range(vehicle_count):
        vehicle_id = f"EV-{RSU_NAME}-{i+1:03d}"
        rsu_state['vehicles'][vehicle_id] = simulate_vehicle(vehicle_id)
    
    add_log(f"Initialized {vehicle_count} vehicles", 'success')
    socketio.emit('vehicles_updated', {
        'vehicles': list(rsu_state['vehicles'].values()),
        'count': len(rsu_state['vehicles'])
    })
    
    # Continuous data collection
    while True:
        time.sleep(random.uniform(2, 5))
        
        if rsu_state['status'] == 'collecting':
            # Update random vehicle data
            vehicle_ids = list(rsu_state['vehicles'].keys())
            if vehicle_ids:
                vehicle_id = random.choice(vehicle_ids)
                rsu_state['vehicles'][vehicle_id] = simulate_vehicle(vehicle_id)
                rsu_state['total_data_collected'] += 1
                
                socketio.emit('vehicle_data_update', {
                    'vehicle': rsu_state['vehicles'][vehicle_id],
                    'total_collected': rsu_state['total_data_collected']
                })

def send_data_to_local_server():
    """Send aggregated vehicle data to local server"""
    if not rsu_state['connected_to_local']:
        add_log('Not connected to local server', 'warning')
        return
    
    rsu_state['status'] = 'transmitting'
    socketio.emit('status_changed', {'status': rsu_state['status']})
    
    # Aggregate vehicle data
    aggregated_data = {
        'rsu_id': RSU_ID,
        'rsu_name': RSU_NAME,
        'vehicle_count': len(rsu_state['vehicles']),
        'avg_speed': sum(v['speed'] for v in rsu_state['vehicles'].values()) / len(rsu_state['vehicles']) if rsu_state['vehicles'] else 0,
        'avg_battery': sum(v['battery_level'] for v in rsu_state['vehicles'].values()) / len(rsu_state['vehicles']) if rsu_state['vehicles'] else 0,
        'avg_efficiency': sum(v['route_efficiency'] for v in rsu_state['vehicles'].values()) / len(rsu_state['vehicles']) if rsu_state['vehicles'] else 0,
        'traffic_distribution': {
            'low': sum(1 for v in rsu_state['vehicles'].values() if v['traffic_density'] == 'low'),
            'medium': sum(1 for v in rsu_state['vehicles'].values() if v['traffic_density'] == 'medium'),
            'high': sum(1 for v in rsu_state['vehicles'].values() if v['traffic_density'] == 'high')
        },
        'timestamp': datetime.now().isoformat(),
        'total_data_points': rsu_state['total_data_collected']
    }
    
    try:
        sio_client.emit('rsu_data', aggregated_data)
        add_log(f"Transmitted data to local server: {len(rsu_state['vehicles'])} vehicles", 'success')
        rsu_state['status'] = 'idle'
        socketio.emit('status_changed', {'status': rsu_state['status']})
    except Exception as e:
        add_log(f"Failed to send data: {str(e)}", 'error')
        rsu_state['status'] = 'idle'
        socketio.emit('status_changed', {'status': rsu_state['status']})

# Socket.IO client event handlers (connection to local server)
@sio_client.on('connect')
def on_connect():
    add_log('Connected to local server', 'success')
    rsu_state['connected_to_local'] = True
    socketio.emit('local_connection_changed', {'connected': True})
    
    # Register RSU with local server
    sio_client.emit('register_rsu', {
        'rsu_id': RSU_ID,
        'rsu_name': RSU_NAME,
        'vehicle_count': len(rsu_state['vehicles'])
    })

@sio_client.on('disconnect')
def on_disconnect():
    add_log('Disconnected from local server', 'warning')
    rsu_state['connected_to_local'] = False
    socketio.emit('local_connection_changed', {'connected': False})

@sio_client.on('optimal_routes')
def on_optimal_routes(data):
    """Receive optimal routes from local server"""
    add_log(f"Received optimal routes update: {data.get('route_count', 0)} routes", 'success')
    rsu_state['optimal_routes'] = data.get('routes', {})
    socketio.emit('routes_updated', data)

@sio_client.on('training_started')
def on_training_started(data):
    add_log('Local server started training with RSU data', 'info')

# Flask routes
@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/api/status')
def get_status():
    return jsonify({
        'name': rsu_state['name'],
        'rsu_id': rsu_state['rsu_id'],
        'connected_to_local': rsu_state['connected_to_local'],
        'vehicle_count': len(rsu_state['vehicles']),
        'total_data_collected': rsu_state['total_data_collected'],
        'status': rsu_state['status'],
        'local_server_url': rsu_state['local_server_url'],
        'logs': logs[:50]
    })

@app.route('/api/vehicles')
def get_vehicles():
    return jsonify({
        'vehicles': list(rsu_state['vehicles'].values()),
        'count': len(rsu_state['vehicles'])
    })

# Socket.IO event handlers (frontend connection)
@socketio.on('connect')
def handle_connect():
    print('Frontend connected to RSU backend')
    emit('name_updated', {'name': rsu_state['name']})
    emit('local_connection_changed', {'connected': rsu_state['connected_to_local']})

@socketio.on('start_collection')
def handle_start_collection():
    rsu_state['status'] = 'collecting'
    add_log('Started continuous data collection', 'info')
    socketio.emit('status_changed', {'status': rsu_state['status']})

@socketio.on('stop_collection')
def handle_stop_collection():
    rsu_state['status'] = 'idle'
    add_log('Stopped data collection', 'info')
    socketio.emit('status_changed', {'status': rsu_state['status']})

@socketio.on('transmit_data')
def handle_transmit_data():
    threading.Thread(target=send_data_to_local_server, daemon=True).start()

@socketio.on('connect_to_local')
def handle_connect_to_local(data):
    url = data.get('url', LOCAL_SERVER_URL)
    threading.Thread(target=connect_to_local_server, args=(url,), daemon=True).start()

def connect_to_local_server(url=None):
    if url:
        rsu_state['local_server_url'] = url
    
    try:
        if sio_client.connected:
            sio_client.disconnect()
        
        add_log(f'Connecting to local server: {rsu_state["local_server_url"]}', 'info')
        sio_client.connect(rsu_state['local_server_url'])
    except Exception as e:
        add_log(f'Connection failed: {str(e)}', 'error')

# Initialize
def initialize():
    add_log(f'RSU {RSU_NAME} initialized', 'success')
    
    # Start vehicle simulation
    threading.Thread(target=collect_vehicle_data, daemon=True).start()
    
    # Auto-connect to local server
    time.sleep(2)
    threading.Thread(target=connect_to_local_server, daemon=True).start()

if __name__ == '__main__':
    threading.Thread(target=initialize, daemon=True).start()
    socketio.run(app, host='0.0.0.0', port=5001, debug=False, allow_unsafe_werkzeug=True)
