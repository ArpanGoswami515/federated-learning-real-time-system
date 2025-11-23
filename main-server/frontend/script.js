// WebSocket connection to main server (use current page's host and port)
const socket = io();

// State management
let connectedServers = [];
let receivedModelsCount = 0;
let globalModelVersion = 0;
let globalAccuracy = 0;

// DOM elements
const connectedServersEl = document.getElementById('connectedServers');
const receivedModelsEl = document.getElementById('receivedModels');
const globalModelVersionEl = document.getElementById('globalModelVersion');
const globalAccuracyEl = document.getElementById('globalAccuracy');
const serversListEl = document.getElementById('serversList');
const activityLogEl = document.getElementById('activityLog');
const startTrainingBtn = document.getElementById('startTrainingBtn');
const aggregateBtn = document.getElementById('aggregateBtn');
const testGlobalBtn = document.getElementById('testGlobalBtn');
const distributeBtn = document.getElementById('distributeBtn');

// Socket event handlers
socket.on('connect', () => {
    addLogEntry('Connected to main server backend', 'success');
    fetchServersList();
    fetchGlobalModel();
});

socket.on('disconnect', () => {
    addLogEntry('Disconnected from main server backend', 'error');
});

socket.on('server_list_update', (data) => {
    connectedServers = data.servers;
    updateServersList();
    updateConnectedServersCount();
    
    // Enable/disable start training button
    startTrainingBtn.disabled = connectedServers.length === 0;
});

socket.on('connection_log', (data) => {
    const logType = data.type === 'connect' ? 'success' : 'warning';
    const icon = data.type === 'connect' ? '🟢' : '🔴';
    addLogEntry(`${icon} ${data.message} (ID: ${data.server_id})`, logType);
});

socket.on('activity_log', (data) => {
    addLogEntry(data.message, data.level);
});

socket.on('model_received_update', (data) => {
    receivedModelsCount = data.total_received;
    updateReceivedModelsCount();
    
    // Enable aggregate button if ready
    aggregateBtn.disabled = data.total_received !== data.total_expected || data.total_received === 0;
});

socket.on('ready_for_aggregation', (data) => {
    aggregateBtn.disabled = false;
    addLogEntry(`✅ All models received! Ready to aggregate ${data.total_models} models`, 'success');
});

socket.on('global_training_started', (data) => {
    addLogEntry(`🚀 Training started on ${data.servers_count} server(s), ${document.getElementById('epochs').value} epochs`, 'success');
    startTrainingBtn.disabled = true;
    aggregateBtn.disabled = true;
    testGlobalBtn.disabled = true;
    distributeBtn.disabled = true;
});

socket.on('aggregation_complete', (data) => {
    globalModelVersion = data.version;
    globalModelVersionEl.textContent = `v${data.version}`;
    
    addLogEntry(`✅ FedAvg complete! Global model v${data.version}, ${data.models_aggregated} models, Avg Acc: ${(data.avg_accuracy * 100).toFixed(2)}%`, 'success');
    
    // Reset buttons
    aggregateBtn.disabled = true;
    testGlobalBtn.disabled = false;
    distributeBtn.disabled = false;
    startTrainingBtn.disabled = false;
    
    receivedModelsCount = 0;
    updateReceivedModelsCount();
    fetchServersList();
});

socket.on('global_test_complete', (data) => {
    globalAccuracy = data.test_accuracy;
    globalAccuracyEl.textContent = `${(data.test_accuracy * 100).toFixed(2)}%`;
    
    addLogEntry(`✅ Global model test: Loss=${data.test_loss.toFixed(4)}, Acc=${(data.test_accuracy * 100).toFixed(2)}% (${data.test_samples} samples)`, 'success');
});

socket.on('distribution_complete', (data) => {
    addLogEntry(`✅ Global model v${data.version} distributed to ${data.servers_count} server(s)`, 'success');
    fetchServersList();
});

// UI update functions
function updateConnectedServersCount() {
    connectedServersEl.textContent = connectedServers.length;
}

function updateReceivedModelsCount() {
    receivedModelsEl.textContent = receivedModelsCount;
}

function updateServersList() {
    if (connectedServers.length === 0) {
        serversListEl.innerHTML = `
            <div class="empty-state">
                <p>No local servers connected yet...</p>
                <p class="hint">Waiting for local servers to connect via WebSocket</p>
            </div>
        `;
        return;
    }

    serversListEl.innerHTML = connectedServers.map(server => `
        <div class="server-card ${server.status}" id="server-${server.id}">
            <div class="server-header">
                <div class="server-name">${server.name}</div>
                <div class="server-status ${server.status}">${formatStatus(server.status)}</div>
            </div>
            <div class="server-info">
                <div>📊 Train Dataset: ${server.train_dataset_size || 0} samples</div>
                <div>🧪 Test Dataset: ${server.test_dataset_size || 0} samples</div>
                <div>🕒 Connected: ${formatTime(server.connected_at)}</div>
                <div>⚡ Last Activity: ${formatTime(server.last_activity)}</div>
            </div>
        </div>
    `).join('');
}

function updateServerCard(serverId, updates) {
    const serverCard = document.getElementById(`server-${serverId}`);
    if (serverCard) {
        if (updates.status) {
            serverCard.className = `server-card ${updates.status}`;
            const statusEl = serverCard.querySelector('.server-status');
            if (statusEl) {
                statusEl.className = `server-status ${updates.status}`;
                statusEl.textContent = formatStatus(updates.status);
            }
        }
    }
}

function addLogEntry(message, type = 'info') {
    const timestamp = new Date().toLocaleTimeString();
    const logEntry = document.createElement('div');
    logEntry.className = `log-entry ${type}`;
    logEntry.innerHTML = `
        <span class="log-time">[${timestamp}]</span>
        <span class="log-message">${message}</span>
    `;
    activityLogEl.insertBefore(logEntry, activityLogEl.firstChild);
    
    // Keep only last 100 entries
    while (activityLogEl.children.length > 100) {
        activityLogEl.removeChild(activityLogEl.lastChild);
    }
}

function formatStatus(status) {
    const statusMap = {
        'idle': 'Idle',
        'training': 'Training',
        'model_received': 'Model Received',
        'model_distributed': 'Model Distributed'
    };
    return statusMap[status] || status;
}

function formatTime(isoString) {
    const date = new Date(isoString);
    return date.toLocaleString();
}

// Fetch initial data
async function fetchServersList() {
    try {
        const response = await fetch('/api/servers');
        const data = await response.json();
        connectedServers = data.servers;
        updateServersList();
        updateConnectedServersCount();
    } catch (error) {
        console.error('Error fetching servers:', error);
    }
}

async function fetchTrainingHistory() {
    try {
        const response = await fetch('/api/training-history');
        const data = await response.json();
        // Can be used for additional visualization if needed
    } catch (error) {
        console.error('Error fetching training history:', error);
    }
}

async function fetchGlobalModel() {
    try {
        const response = await fetch('/api/global-model');
        const data = await response.json();
        
        globalModelVersion = data.version;
        globalModelVersionEl.textContent = `v${data.version}`;
        
        if (data.test_accuracy > 0) {
            globalAccuracy = data.test_accuracy;
            globalAccuracyEl.textContent = `${(data.test_accuracy * 100).toFixed(2)}%`;
        }
        
        // Enable test/distribute if model exists
        if (data.version > 0) {
            testGlobalBtn.disabled = false;
            distributeBtn.disabled = false;
        }
    } catch (error) {
        console.error('Error fetching global model:', error);
    }
}

async function fetchReceivedModels() {
    try {
        const response = await fetch('/api/received-models');
        const data = await response.json();
        
        receivedModelsCount = data.total;
        updateReceivedModelsCount();
        
        aggregateBtn.disabled = !data.ready_for_aggregation;
    } catch (error) {
        console.error('Error fetching received models:', error);
    }
}

// Start training button handler
startTrainingBtn.addEventListener('click', () => {
    if (connectedServers.length === 0) {
        alert('No local servers connected. Please wait for servers to connect.');
        return;
    }

    const epochs = parseInt(document.getElementById('epochs').value);
    const learningRate = parseFloat(document.getElementById('learningRate').value);

    socket.emit('start_global_training', {
        round: 1,
        epochs: epochs,
        learning_rate: learningRate
    });

    addLogEntry(`🚀 Initiating training: Epochs ${epochs}, LR ${learningRate}`, 'warning');
});

aggregateBtn.addEventListener('click', () => {
    socket.emit('aggregate_models');
    addLogEntry('🔄 Starting FedAvg aggregation...', 'warning');
    aggregateBtn.disabled = true;
});

testGlobalBtn.addEventListener('click', () => {
    socket.emit('test_global_model');
    addLogEntry('🧪 Testing global model...', 'warning');
    testGlobalBtn.disabled = true;
    setTimeout(() => { testGlobalBtn.disabled = false; }, 3000);
});

distributeBtn.addEventListener('click', () => {
    if (connectedServers.length === 0) {
        alert('No local servers connected to distribute model.');
        return;
    }
    
    socket.emit('distribute_global_model');
    addLogEntry('📤 Distributing global model to all servers...', 'warning');
});

// Initialize
fetchServersList();
fetchTrainingHistory();
fetchGlobalModel();
addLogEntry('Dashboard initialized and ready', 'success');

// Periodically update data
setInterval(() => {
    fetchReceivedModels();
}, 2000);
