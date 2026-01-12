from flask import Flask, render_template, jsonify, send_from_directory, request
from flask_socketio import SocketIO
from flask_cors import CORS
import socketio
import random
import time
import threading
import logging
import os
import uuid
import numpy as np

app = Flask(__name__, static_folder='../frontend', template_folder='../frontend')
app.config['SECRET_KEY'] = 'local-server-secret-key'
CORS(app)
socketio_server = SocketIO(app, cors_allowed_origins="*")

# WebSocket client to connect to main server
sio_client = socketio.Client()

# Generate persistent client ID (survives reconnections)
CLIENT_UUID = str(uuid.uuid4())

# Simulated datasets (train and test)
# In real implementation, load actual data
def generate_mock_dataset(size):
    """Generate mock dataset for simulation"""
    return {
        'X': np.random.randn(size, 10).tolist(),  # 10 features
        'y': np.random.randint(0, 2, size).tolist()  # Binary classification
    }

train_dataset = generate_mock_dataset(random.randint(500, 2000))
test_dataset = generate_mock_dataset(random.randint(100, 500))

# Model weights (simulated neural network)
local_model = {
    'weights': [random.uniform(-1, 1) for _ in range(100)],  # 100 weights
    'version': 0,
    'last_trained': None,
    'last_tested': None
}

# Server state
server_state = {
    'name': 'Unregistered Server',
    'connected': False,
    'status': 'idle',
    'train_dataset_size': len(train_dataset['X']),
    'test_dataset_size': len(test_dataset['X']),
    'current_epoch': 0,
    'current_loss': 0,
    'current_accuracy': 0,
    'test_accuracy': 0,
    'test_loss': 0,
    'training_active': False,
    'model_version': 0,
    'logs': []
}

# RSU Management
connected_rsus = {}  # rsu_id -> rsu_data
rsu_data_collection = []  # Collected vehicle data from RSUs

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def add_log(message, level='info'):
    """Add log entry to server state"""
    timestamp = time.strftime('%H:%M:%S')
    log_entry = {
        'timestamp': timestamp,
        'message': message,
        'level': level
    }
    server_state['logs'].insert(0, log_entry)
    server_state['logs'] = server_state['logs'][:50]  # Keep last 50 logs
    
    # Broadcast to frontend
    socketio_server.emit('log_update', log_entry)
    logger.info(f'[{timestamp}] {message}')


# RSU Socket.IO event handlers (RSUs connecting to this local server)
@socketio_server.on('register_rsu')
def handle_rsu_registration(data):
    rsu_id = data.get('rsu_id')
    rsu_name = data.get('rsu_name', f'RSU-{rsu_id[:8]}')
    
    connected_rsus[rsu_id] = {
        'rsu_id': rsu_id,
        'rsu_name': rsu_name,
        'vehicle_count': data.get('vehicle_count', 0),
        'connected_at': time.time(),
        'data_received': 0,
        'socket_sid': request.sid
    }
    
    add_log(f'RSU registered: {rsu_name} ({len(connected_rsus)} total RSUs)', 'success')
    socketio_server.emit('rsu_list_update', {
        'rsus': list(connected_rsus.values()),
        'count': len(connected_rsus)
    })


@socketio_server.on('rsu_data')
def handle_rsu_data(data):
    """Receive vehicle data from RSU"""
    rsu_id = data.get('rsu_id')
    
    if rsu_id in connected_rsus:
        connected_rsus[rsu_id]['data_received'] += 1
        connected_rsus[rsu_id]['last_data'] = data
        
        # Store data for training
        rsu_data_collection.append(data)
        
        add_log(f'Received data from {data.get("rsu_name")}: {data.get("vehicle_count")} vehicles', 'info')
        socketio_server.emit('rsu_data_received', {
            'rsu_name': data.get('rsu_name'),
            'vehicle_count': data.get('vehicle_count'),
            'total_rsus': len(connected_rsus),
            'total_data_points': len(rsu_data_collection)
        })


# Main server connection events
@sio_client.on('connect')
def on_connect():
    add_log('Connected to main server, awaiting registration...', 'info')
    
    # Register with main server (include persistent client UUID)
    sio_client.emit('register_local_server', {
        'client_uuid': CLIENT_UUID,
        'name': server_state['name'],
        'train_dataset_size': server_state['train_dataset_size'],
        'test_dataset_size': server_state['test_dataset_size']
    })


@sio_client.on('disconnect')
def on_disconnect():
    server_state['connected'] = False
    server_state['status'] = 'disconnected'
    add_log('Disconnected from main server', 'error')
    
    # Broadcast connection status to all frontend clients
    socketio_server.emit('connection_status_changed', {
        'connected': False
    })


@sio_client.on('registration_confirmed')
def on_registration(data):
    # Update server name with assigned name from main server
    assigned_name = data.get('assigned_name', server_state['name'])
    server_state['name'] = assigned_name
    server_state['connected'] = True
    
    add_log(f"Registration confirmed: {data['message']}", 'success')
    add_log(f"Train dataset: {server_state['train_dataset_size']} samples, Test dataset: {server_state['test_dataset_size']} samples", 'info')
    server_state['status'] = 'idle'
    
    # Send name update to frontend (not broadcast, just emit to this server's frontend)
    socketio_server.emit('name_updated', {
        'name': assigned_name
    })
    
    # Send connection status update to frontend
    socketio_server.emit('connection_status_changed', {
        'connected': True
    })


@sio_client.on('start_training')
def on_start_training(data):
    """Receive training command from main server"""
    add_log(f"📩 Received training command from main server: Round {data['round']}, Epochs {data['epochs']}", 'warning')
    
    if not server_state['training_active']:
        # Start training in background thread
        training_thread = threading.Thread(
            target=simulate_training,
            args=(data['epochs'], data.get('learning_rate', 0.01))
        )
        training_thread.daemon = True
        training_thread.start()


@sio_client.on('weights_received')
def on_weights_received(data):
    """Acknowledgment that main server received model weights"""
    add_log('✅ Main server confirmed model receipt', 'success')
    logger.info(f'Weights acknowledgment received: {data.get("message")}')


@sio_client.on('global_model_distribution')
def on_global_model_distribution(data):
    """Receive updated global model from main server"""
    add_log('📥 Received global model from main server', 'success')
    
    # Update local model with global weights
    local_model['weights'] = data.get('weights', local_model['weights'])
    local_model['version'] = data.get('version', local_model['version'] + 1)
    server_state['model_version'] = local_model['version']
    
    add_log(f'✅ Global model applied (Version: {local_model["version"]})', 'success')
    
    # Generate optimal routes based on trained model and send to RSUs
    generate_and_send_routes_to_rsus()
    
    # Broadcast model update to frontend
    socketio_server.emit('model_updated', {
        'version': local_model['version'],
        'accuracy': data.get('global_accuracy', 0),
        'message': 'Global model received and applied'
    })
    
    server_state['status'] = 'idle'


def generate_and_send_routes_to_rsus():
    """Generate optimal routes for vehicles and send to RSUs"""
    if not connected_rsus:
        return
    
    add_log(f'🛣️ Generating optimal routes for {len(connected_rsus)} RSUs', 'info')
    
    # Simulate route generation for each RSU's vehicles
    for rsu_id, rsu_data in connected_rsus.items():
        last_data = rsu_data.get('last_data', {})
        vehicle_count = last_data.get('vehicle_count', 0)
        
        # Generate mock optimal routes
        routes = {}
        for i in range(min(vehicle_count, 10)):  # Limit to 10 routes for simulation
            vehicle_id = f"EV-{rsu_data['rsu_name']}-{i+1:03d}"
            routes[vehicle_id] = {
                'path': f"Route-{random.choice(['A', 'B', 'C'])}-Optimized",
                'estimated_time': f"{random.randint(10, 45)} min",
                'efficiency_gain': f"+{random.randint(5, 25)}%"
            }
        
        rsu_sid = rsu_data.get('socket_sid')
        if not rsu_sid:
            continue

        # Send routes to the specific RSU client (not broadcast)
        socketio_server.emit('optimal_routes', {
            'rsu_id': rsu_id,
            'rsu_name': rsu_data.get('rsu_name'),
            'routes': routes,
            'route_count': len(routes),
            'model_version': local_model['version']
        }, to=rsu_sid)
    
    add_log(f'✅ Optimal routes sent to RSUs', 'success')


def simulate_training(epochs, learning_rate):
    """Simulate local training process using RSU vehicle data"""
    server_state['training_active'] = True
    server_state['status'] = 'training'
    
    # Use RSU data for training context
    total_vehicles = sum(rsu.get('last_data', {}).get('vehicle_count', 0) for rsu in connected_rsus.values())
    data_points = len(rsu_data_collection)
    
    add_log(f'🚀 Starting training: {epochs} epochs, LR={learning_rate}, RSU Data: {data_points} collections from {len(connected_rsus)} RSUs, {total_vehicles} vehicles', 'warning')

    # Notify RSUs that training has started (targeted)
    for rsu_data in connected_rsus.values():
        rsu_sid = rsu_data.get('socket_sid')
        if rsu_sid:
            socketio_server.emit('training_started', {
                'epochs': epochs,
                'learning_rate': learning_rate,
                'rsu_data_points': data_points
            }, to=rsu_sid)
    
    for epoch in range(1, epochs + 1):
        if not server_state['training_active']:
            break
        
        # Simulate training with improving metrics based on vehicle data
        base_loss = 2.0 * (1 - epoch / epochs)
        base_acc = 0.5 + (epoch / epochs) * 0.45
        
        # Add some noise but maintain improvement trend
        loss = base_loss + random.uniform(-0.08, 0.05)
        accuracy = base_acc + random.uniform(-0.03, 0.05)
        
        server_state['current_epoch'] = epoch
        server_state['current_loss'] = max(0.01, loss)
        server_state['current_accuracy'] = min(0.99, max(0.5, accuracy))
        
        # Update local model weights (simulate gradient descent with RSU data)
        for i in range(len(local_model['weights'])):
            local_model['weights'][i] += random.gauss(0, 0.01)
        
        # Update frontend
        socketio_server.emit('training_progress', {
            'epoch': epoch,
            'total_epochs': epochs,
            'loss': server_state['current_loss'],
            'accuracy': server_state['current_accuracy']
        })
        
        add_log(f"📊 Epoch {epoch}/{epochs}: Loss={server_state['current_loss']:.4f}, Acc={server_state['current_accuracy']:.4f}")
        
        # Simulate training time
        time.sleep(1.5)
    
    # Training complete
    local_model['last_trained'] = time.time()
    local_model['version'] += 1
    server_state['model_version'] = local_model['version']
    
    add_log(f'✅ Training complete! Final Loss: {server_state["current_loss"]:.4f}, Final Acc: {server_state["current_accuracy"]:.4f}', 'success')
    
    server_state['training_active'] = False
    server_state['status'] = 'trained'
    
    # Broadcast training completion to frontend
    socketio_server.emit('training_complete', {
        'final_loss': server_state['current_loss'],
        'final_accuracy': server_state['current_accuracy'],
        'model_version': local_model['version']
    })


def simulate_testing():
    """Simulate model testing on local test dataset"""
    server_state['status'] = 'testing'
    add_log(f'🧪 Testing model on local test dataset ({server_state["test_dataset_size"]} samples)...', 'warning')
    
    # Simulate testing process
    time.sleep(2)
    
    # Simulate test metrics (slightly different from training)
    test_loss = server_state['current_loss'] + random.uniform(-0.1, 0.15)
    test_acc = server_state['current_accuracy'] + random.uniform(-0.05, 0.02)
    
    server_state['test_loss'] = max(0.01, test_loss)
    server_state['test_accuracy'] = min(0.99, max(0.4, test_acc))
    
    local_model['last_tested'] = time.time()
    
    add_log(f'✅ Testing complete! Test Loss: {server_state["test_loss"]:.4f}, Test Acc: {server_state["test_accuracy"]:.4f}', 'success')
    
    server_state['status'] = 'tested'
    
    # Broadcast test results to frontend
    socketio_server.emit('test_complete', {
        'test_loss': server_state['test_loss'],
        'test_accuracy': server_state['test_accuracy']
    })
    
    return {
        'test_loss': server_state['test_loss'],
        'test_accuracy': server_state['test_accuracy']
    }


def send_model_to_server():
    """Send trained model to main server"""
    if not sio_client.connected:
        add_log('❌ Cannot send model: Not connected to main server', 'error')
        server_state['status'] = 'idle'
        return
    
    try:
        add_log(f'📤 Sending model to main server (Version: {local_model["version"]})...', 'warning')
        server_state['status'] = 'sending_model'
        
        # Send model weights to main server
        sio_client.emit('model_weights', {
            'weights': local_model['weights'],
            'samples_count': server_state['train_dataset_size'],
            'final_loss': server_state['current_loss'],
            'final_accuracy': server_state['current_accuracy'],
            'model_version': local_model['version']
        })
        
        logger.info(f'Model weights emitted to main server: {len(local_model["weights"])} weights, {server_state["train_dataset_size"]} samples')
        add_log('✅ Model sent to main server', 'success')
        server_state['status'] = 'model_sent'
    except Exception as e:
        add_log(f'❌ Error sending model: {str(e)}', 'error')
        logger.error(f'Error sending model weights: {str(e)}')
        server_state['status'] = 'idle'
    
    # Broadcast to frontend
    socketio_server.emit('model_sent', {
        'version': local_model['version'],
        'samples': server_state['train_dataset_size']
    })


# Flask routes
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files"""
    return send_from_directory(app.static_folder, filename)


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get current server status"""
    status = server_state.copy()
    status['connected_rsus'] = len(connected_rsus)
    status['rsu_data_points'] = len(rsu_data_collection)
    return jsonify(status)


@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Get server logs"""
    return jsonify({'logs': server_state['logs']})


@app.route('/api/rsus', methods=['GET'])
def get_rsus():
    """Get connected RSUs information"""
    return jsonify({
        'rsus': list(connected_rsus.values()),
        'count': len(connected_rsus),
        'total_data_collected': len(rsu_data_collection)
    })


# WebSocket events for frontend
@socketio_server.on('connect')
def handle_frontend_connect():
    logger.info('Frontend connected')


@socketio_server.on('manual_connect')
def handle_manual_connect(data):
    """Manually connect to main server"""
    # Get URL from data or use environment variable
    custom_url = data.get('url', '').strip()
    
    if custom_url:
        # User provided a custom URL
        # Ensure it has http:// prefix
        if not custom_url.startswith('http://') and not custom_url.startswith('https://'):
            custom_url = 'http://' + custom_url
        main_server_url = custom_url
    else:
        # Use environment variable (Docker service name)
        main_server_url = os.getenv('MAIN_SERVER_URL', 'http://main-server:5000')
    
    add_log(f'Attempting to connect to main server: {main_server_url}', 'warning')
    
    try:
        if not sio_client.connected:
            sio_client.connect(main_server_url, wait_timeout=10)
        else:
            add_log('Already connected to main server', 'warning')
    except Exception as e:
        add_log(f'Connection failed: {str(e)}', 'error')


@socketio_server.on('manual_disconnect')
def handle_manual_disconnect():
    """Manually disconnect from main server"""
    if sio_client.connected:
        sio_client.disconnect()
        add_log('Manually disconnected from main server', 'warning')


@socketio_server.on('train_model')
def handle_train_model(data):
    """Handle training request from frontend"""
    epochs = data.get('epochs', 10)
    learning_rate = data.get('learning_rate', 0.01)
    
    if server_state['training_active']:
        add_log('❌ Training already in progress', 'error')
        return
    
    # Start training in background thread
    training_thread = threading.Thread(
        target=simulate_training,
        args=(epochs, learning_rate)
    )
    training_thread.daemon = True
    training_thread.start()


@socketio_server.on('test_model')
def handle_test_model():
    """Handle testing request from frontend"""
    if server_state['training_active']:
        add_log('❌ Cannot test: Training in progress', 'error')
        return
    
    # Run test in background thread
    test_thread = threading.Thread(target=simulate_testing)
    test_thread.daemon = True
    test_thread.start()


@socketio_server.on('send_model')
def handle_send_model():
    """Handle send model request from frontend"""
    if server_state['training_active']:
        add_log('❌ Cannot send model: Training in progress', 'error')
        return
    
    if not local_model['last_trained']:
        add_log('❌ No trained model to send. Train the model first.', 'error')
        return
    
    # Send model in background thread
    send_thread = threading.Thread(target=send_model_to_server)
    send_thread.daemon = True
    send_thread.start()


def auto_connect_to_main_server():
    """Automatically connect to main server on startup"""
    main_server_url = os.getenv('MAIN_SERVER_URL', 'http://main-server:5000')
    max_retries = 15
    retry_delay = 5
    
    # Wait a bit for main server to be fully ready
    time.sleep(3)
    
    for attempt in range(1, max_retries + 1):
        try:
            add_log(f'Connecting to main server (attempt {attempt}/{max_retries})...', 'warning')
            sio_client.connect(main_server_url, wait_timeout=10)
            add_log('Successfully connected to main server!', 'success')
            break
        except Exception as e:
            add_log(f'Connection attempt {attempt} failed: {str(e)}', 'error')
            if attempt < max_retries:
                time.sleep(retry_delay)
            else:
                add_log('Failed to connect to main server after all retries. You can connect manually from the dashboard.', 'error')


if __name__ == '__main__':
    # Auto-connection disabled - users must connect manually from dashboard
    add_log('Local server started. Use the dashboard to connect to main server.', 'info')
    
    logger.info(f'Starting Local Server: {server_state["name"]}')
    socketio_server.run(app, host='0.0.0.0', port=5001, debug=True, allow_unsafe_werkzeug=True)
