from flask import Flask, render_template, jsonify, request, send_from_directory
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import uuid
import datetime
import logging
import time
import random
import numpy as np

app = Flask(__name__, static_folder='../frontend', template_folder='../frontend')
app.config['SECRET_KEY'] = 'federated-learning-secret-key'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Store connected local servers
connected_servers = {}  # session_id -> server_info
training_history = []
server_counter = 0  # Global counter for server naming
server_name_map = {}  # client_uuid -> assigned_name (persistent across reconnections)
server_uuid_to_sid = {}  # client_uuid -> current_session_id (for active connections)

# Global model state
global_model = {
    'weights': [random.uniform(-1, 1) for _ in range(100)],  # 100 weights
    'version': 0,
    'last_aggregated': None,
    'test_accuracy': 0,
    'test_loss': 0
}

# Received models from local servers
received_models = {}

# Test dataset (global server has test dataset only)
test_dataset_size = random.randint(200, 800)

# Activity logs
activity_logs = []

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def add_log(message, level='info'):
    """Add log entry to activity logs"""
    timestamp = time.strftime('%H:%M:%S')
    log_entry = {
        'timestamp': timestamp,
        'message': message,
        'level': level
    }
    activity_logs.insert(0, log_entry)
    activity_logs[:] = activity_logs[:100]  # Keep last 100 logs
    
    # Broadcast to all dashboard clients
    socketio.emit('activity_log', log_entry)
    logger.info(f'[{timestamp}] {message}')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files"""
    return send_from_directory(app.static_folder, filename)


@app.route('/api/servers', methods=['GET'])
def get_servers():
    """Get all connected local servers"""
    return jsonify({
        'servers': list(connected_servers.values()),
        'total': len(connected_servers)
    })


@app.route('/api/training-history', methods=['GET'])
def get_training_history():
    """Get training history"""
    return jsonify({
        'history': training_history[-50:]  # Last 50 entries
    })


@app.route('/api/activity-logs', methods=['GET'])
def get_activity_logs():
    """Get activity logs"""
    return jsonify({
        'logs': activity_logs[:50]  # Last 50 logs
    })


@app.route('/api/global-model', methods=['GET'])
def get_global_model():
    """Get global model info"""
    return jsonify({
        'version': global_model['version'],
        'test_accuracy': global_model['test_accuracy'],
        'test_loss': global_model['test_loss'],
        'last_aggregated': global_model['last_aggregated']
    })


@app.route('/api/received-models', methods=['GET'])
def get_received_models():
    """Get info about received models from local servers"""
    models_info = []
    for server_id, model_data in received_models.items():
        if server_id in connected_servers:
            models_info.append({
                'server_name': connected_servers[server_id]['name'],
                'samples': model_data['samples_count'],
                'accuracy': model_data['final_accuracy'],
                'loss': model_data['final_loss'],
                'version': model_data.get('model_version', 0)
            })
    return jsonify({
        'models': models_info,
        'total': len(models_info),
        'ready_for_aggregation': len(models_info) == len(connected_servers) and len(connected_servers) > 0
    })


@socketio.on('connect')
def handle_connect():
    logger.info(f'Client connected: {request.sid}')


@socketio.on('disconnect')
def handle_disconnect():
    """Handle local server disconnection"""
    if request.sid in connected_servers:
        server_info = connected_servers[request.sid]
        server_name = server_info['name']
        client_uuid = server_info.get('client_uuid')
        logger.info(f'Local server disconnected: {server_name}')
        
        # Remove from received models if present
        if request.sid in received_models:
            del received_models[request.sid]
        
        # Remove from uuid->sid mapping
        if client_uuid and client_uuid in server_uuid_to_sid:
            del server_uuid_to_sid[client_uuid]
        
        # Broadcast disconnection log
        add_log(f'🔴 {server_name} disconnected', 'error')
        
        socketio.emit('connection_log', {
            'timestamp': datetime.datetime.now().isoformat(),
            'type': 'disconnect',
            'server_name': server_name,
            'server_id': request.sid[:8],
            'message': f'{server_name} disconnected'
        })
        
        # Keep server_name_map intact for reconnections (indexed by client_uuid)
        del connected_servers[request.sid]
        
        # Broadcast updated server list
        socketio.emit('server_list_update', {
            'servers': list(connected_servers.values()),
            'total': len(connected_servers)
        })


@socketio.on('register_local_server')
def handle_register(data):
    """Register a new local server"""
    server_id = request.sid
    client_uuid = data.get('client_uuid')  # Persistent UUID from client
    
    # Check if already registered in current session
    if server_id in connected_servers:
        logger.warning(f'Server {server_id[:8]} already registered as {connected_servers[server_id]["name"]}')
        emit('registration_confirmed', {
            'server_id': server_id,
            'assigned_name': connected_servers[server_id]['name'],
            'message': f'Already registered as {connected_servers[server_id]["name"]}'
        })
        return
    
    # Check if this client_uuid was previously connected (reconnection)
    if client_uuid and client_uuid in server_name_map:
        assigned_name = server_name_map[client_uuid]
        logger.info(f'Server {server_id[:8]} reconnecting with UUID {client_uuid[:8]} as {assigned_name}')
    else:
        # New server - assign new sequential number
        global server_counter
        server_counter += 1
        assigned_name = f'Server-{server_counter}'
        if client_uuid:
            server_name_map[client_uuid] = assigned_name
            logger.info(f'New server registered: {assigned_name} with UUID {client_uuid[:8]}')
        else:
            logger.warning(f'Server registered without UUID: {assigned_name}')
    
    # Update uuid->sid mapping
    if client_uuid:
        server_uuid_to_sid[client_uuid] = server_id
    
    server_info = {
        'id': server_id,
        'client_uuid': client_uuid,
        'name': assigned_name,
        'connected_at': datetime.datetime.now().isoformat(),
        'status': 'idle',
        'train_dataset_size': data.get('train_dataset_size', 0),
        'test_dataset_size': data.get('test_dataset_size', 0),
        'last_activity': datetime.datetime.now().isoformat()
    }
    
    connected_servers[server_id] = server_info
    logger.info(f'Local server registered: {assigned_name} (ID: {server_id[:8]})')
    
    add_log(f'🟢 {assigned_name} connected (Train: {server_info["train_dataset_size"]}, Test: {server_info["test_dataset_size"]} samples)', 'success')
    
    # Send confirmation to the connecting server with assigned name
    emit('registration_confirmed', {
        'server_id': server_id,
        'assigned_name': assigned_name,
        'message': f'Successfully registered as {assigned_name}'
    })
    
    # Broadcast updated server list to all clients
    socketio.emit('server_list_update', {
        'servers': list(connected_servers.values()),
        'total': len(connected_servers)
    })
    
    # Broadcast connection log to all dashboard clients
    socketio.emit('connection_log', {
        'timestamp': datetime.datetime.now().isoformat(),
        'type': 'connect',
        'server_name': assigned_name,
        'server_id': server_id[:8],
        'message': f'{assigned_name} connected successfully'
    })


@socketio.on('local_training_update')
def handle_training_update(data):
    """Receive training updates from local servers"""
    server_id = request.sid
    if server_id in connected_servers:
        connected_servers[server_id]['status'] = data.get('status', 'training')
        connected_servers[server_id]['last_activity'] = datetime.datetime.now().isoformat()
        
        # Log training update
        training_log = {
            'timestamp': datetime.datetime.now().isoformat(),
            'server_id': server_id,
            'server_name': connected_servers[server_id]['name'],
            'epoch': data.get('epoch', 0),
            'loss': data.get('loss', 0),
            'accuracy': data.get('accuracy', 0)
        }
        training_history.append(training_log)
        
        # Broadcast training update to all dashboard clients
        socketio.emit('training_update', training_log)
        
        logger.info(f'Training update from {connected_servers[server_id]["name"]}: '
                   f'Epoch {data.get("epoch")}, Loss: {data.get("loss")}, Acc: {data.get("accuracy")}')


@socketio.on('start_global_training')
def handle_start_training(data):
    """Initiate global training round - send training command to all local servers"""
    logger.info('Starting global training round...')
    
    if len(connected_servers) == 0:
        add_log('❌ No servers connected to start training', 'error')
        emit('training_error', {'message': 'No servers connected'})
        return
    
    add_log(f'🚀 Starting training round on {len(connected_servers)} servers...', 'warning')
    
    # Send training command to all connected local servers
    for server_id in connected_servers:
        socketio.emit('start_training', {
            'round': data.get('round', 1),
            'epochs': data.get('epochs', 10),
            'learning_rate': data.get('learning_rate', 0.01)
        }, room=server_id)
        
        connected_servers[server_id]['status'] = 'training'
        add_log(f'  • Sent training command to {connected_servers[server_id]["name"]}', 'info')
    
    # Notify dashboard
    socketio.emit('global_training_started', {
        'timestamp': datetime.datetime.now().isoformat(),
        'servers_count': len(connected_servers),
        'epochs': data.get('epochs', 10)
    })


@socketio.on('model_weights')
def handle_model_weights(data):
    """Receive model weights from local servers"""
    server_id = request.sid
    if server_id in connected_servers:
        server_name = connected_servers[server_id]['name']
        
        # Store received model
        received_models[server_id] = {
            'weights': data.get('weights', []),
            'samples_count': data.get('samples_count', 0),
            'final_loss': data.get('final_loss', 0),
            'final_accuracy': data.get('final_accuracy', 0),
            'model_version': data.get('model_version', 0),
            'received_at': time.time()
        }
        
        connected_servers[server_id]['status'] = 'model_received'
        connected_servers[server_id]['last_activity'] = datetime.datetime.now().isoformat()
        
        add_log(f'📥 Received model from {server_name} (Samples: {data.get("samples_count")}, Acc: {data.get("final_accuracy", 0):.4f})', 'success')
        
        logger.info(f'Received model weights from {server_name}')
        
        # Acknowledge receipt
        emit('weights_received', {
            'message': 'Model weights received successfully',
            'timestamp': datetime.datetime.now().isoformat()
        })
        
        # Broadcast model received update
        socketio.emit('model_received_update', {
            'server_name': server_name,
            'samples': data.get('samples_count', 0),
            'accuracy': data.get('final_accuracy', 0),
            'total_received': len(received_models),
            'total_expected': len(connected_servers)
        })
        
        # Check if all servers have submitted weights
        if len(received_models) == len(connected_servers) and len(connected_servers) > 0:
            add_log(f'✅ All {len(connected_servers)} servers submitted models. Ready for aggregation!', 'warning')
            socketio.emit('ready_for_aggregation', {
                'total_models': len(received_models)
            })


@socketio.on('aggregate_models')
def handle_aggregate_models():
    """Perform FedAvg aggregation on received models"""
    if len(received_models) == 0:
        add_log('❌ No models to aggregate', 'error')
        emit('aggregation_error', {'message': 'No models received'})
        return
    
    add_log(f'🔄 Starting FedAvg aggregation with {len(received_models)} models...', 'warning')
    
    # Simulate aggregation process
    time.sleep(2)
    
    # FedAvg: Weighted average based on dataset sizes
    total_samples = sum(model['samples_count'] for model in received_models.values())
    
    # Initialize aggregated weights
    num_weights = len(list(received_models.values())[0]['weights'])
    aggregated_weights = [0.0] * num_weights
    
    # Weighted aggregation
    for server_id, model_data in received_models.items():
        weight_factor = model_data['samples_count'] / total_samples
        server_name = connected_servers[server_id]['name']
        
        add_log(f'  • {server_name}: weight={weight_factor:.4f} ({model_data["samples_count"]} samples)', 'info')
        
        for i in range(num_weights):
            aggregated_weights[i] += weight_factor * model_data['weights'][i]
    
    # Update global model
    global_model['weights'] = aggregated_weights
    global_model['version'] += 1
    global_model['last_aggregated'] = time.time()
    
    # Calculate average accuracy from local models
    avg_accuracy = sum(m['final_accuracy'] for m in received_models.values()) / len(received_models)
    
    add_log(f'✅ Aggregation complete! Global model version: {global_model["version"]}, Avg local acc: {avg_accuracy:.4f}', 'success')
    
    # Broadcast aggregation complete
    socketio.emit('aggregation_complete', {
        'version': global_model['version'],
        'models_aggregated': len(received_models),
        'total_samples': total_samples,
        'avg_accuracy': avg_accuracy
    })
    
    # Clear received models after aggregation
    received_models.clear()
    
    # Update server statuses
    for server_id in connected_servers:
        connected_servers[server_id]['status'] = 'idle'


@socketio.on('test_global_model')
def handle_test_global_model():
    """Test global model on server's test dataset"""
    add_log(f'🧪 Testing global model (v{global_model["version"]}) on test dataset ({test_dataset_size} samples)...', 'warning')
    
    # Simulate testing
    time.sleep(2)
    
    # Simulate test results (better than average local results due to aggregation)
    test_loss = random.uniform(0.3, 0.6)
    test_acc = random.uniform(0.75, 0.92)
    
    global_model['test_loss'] = test_loss
    global_model['test_accuracy'] = test_acc
    
    add_log(f'✅ Global model test complete! Test Loss: {test_loss:.4f}, Test Acc: {test_acc:.4f}', 'success')
    
    # Broadcast test results
    socketio.emit('global_test_complete', {
        'version': global_model['version'],
        'test_loss': test_loss,
        'test_accuracy': test_acc,
        'test_samples': test_dataset_size
    })


@socketio.on('distribute_global_model')
def handle_distribute_global_model():
    """Distribute global model to all connected local servers"""
    if len(connected_servers) == 0:
        add_log('❌ No servers connected to distribute model', 'error')
        emit('distribution_error', {'message': 'No servers connected'})
        return
    
    add_log(f'📤 Distributing global model (v{global_model["version"]}) to {len(connected_servers)} servers...', 'warning')
    
    # Send global model to all connected servers
    for server_id in connected_servers:
        server_name = connected_servers[server_id]['name']
        
        socketio.emit('global_model_distribution', {
            'weights': global_model['weights'],
            'version': global_model['version'],
            'global_accuracy': global_model['test_accuracy'],
            'global_loss': global_model['test_loss']
        }, room=server_id)
        
        add_log(f'  ✓ Sent to {server_name}', 'info')
        connected_servers[server_id]['status'] = 'model_distributed'
    
    add_log(f'✅ Global model distributed to all {len(connected_servers)} servers', 'success')
    
    # Broadcast distribution complete
    socketio.emit('distribution_complete', {
        'version': global_model['version'],
        'servers_count': len(connected_servers)
    })


if __name__ == '__main__':
    logger.info('Starting Main Server...')
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)
