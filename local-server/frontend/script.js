// Connect to local server's backend (use current page's host and port)
const socket = io();

// DOM elements
const serverNameEl = document.getElementById('serverName');
const connectionStatusEl = document.getElementById('connectionStatus');
const connectionIndicatorEl = document.getElementById('connectionIndicator');
const serverStatusEl = document.getElementById('serverStatus');
const trainDatasetSizeEl = document.getElementById('trainDatasetSize');
const testDatasetSizeEl = document.getElementById('testDatasetSize');
const modelVersionEl = document.getElementById('modelVersion');
const currentEpochEl = document.getElementById('currentEpoch');
const currentLossEl = document.getElementById('currentLoss');
const currentAccuracyEl = document.getElementById('currentAccuracy');
const testLossEl = document.getElementById('testLoss');
const testAccuracyEl = document.getElementById('testAccuracy');
const logsContainerEl = document.getElementById('logsContainer');
const connectBtn = document.getElementById('connectBtn');
const disconnectBtn = document.getElementById('disconnectBtn');
const mainServerUrlInput = document.getElementById('mainServerUrl');
const trainBtn = document.getElementById('trainBtn');
const testBtn = document.getElementById('testBtn');
const sendModelBtn = document.getElementById('sendModelBtn');
const epochsInput = document.getElementById('epochsInput');
const learningRateInput = document.getElementById('learningRateInput');

// Socket event handlers
socket.on('connect', () => {
    console.log('Connected to local server backend');
    fetchStatus();
});

socket.on('log_update', (data) => {
    addLogEntry(data.message, data.level, data.timestamp);
});

socket.on('name_updated', (data) => {
    serverNameEl.textContent = data.name;
    addLogEntry(`Server name assigned: ${data.name}`, 'success');
    // Fetch updated status to ensure UI is in sync
    fetchStatus();
});

socket.on('connection_status_changed', (data) => {
    updateConnectionStatus(data.connected);
});

socket.on('training_progress', (data) => {
    updateTrainingProgress(data);
});

socket.on('training_complete', (data) => {
    addLogEntry(`Training complete! Final Acc: ${(data.final_accuracy * 100).toFixed(2)}%`, 'success');
    sendModelBtn.disabled = false;
    trainBtn.disabled = false;
    testBtn.disabled = false;
    // Fetch status to sync server state immediately
    fetchStatus();
});

socket.on('test_complete', (data) => {
    testLossEl.textContent = data.test_loss.toFixed(4);
    testAccuracyEl.textContent = (data.test_accuracy * 100).toFixed(2) + '%';
    addLogEntry(`Test complete! Test Acc: ${(data.test_accuracy * 100).toFixed(2)}%`, 'success');
    testBtn.disabled = false;
    trainBtn.disabled = false;
});

socket.on('model_sent', (data) => {
    addLogEntry(`Model v${data.version} sent to main server`, 'success');
    sendModelBtn.disabled = false;
    trainBtn.disabled = false;
});

socket.on('model_updated', (data) => {
    modelVersionEl.textContent = `v${data.version}`;
    addLogEntry(data.message, 'success');
    trainBtn.disabled = false;
    testBtn.disabled = false;
});

socket.on('rsu_list_update', (data) => {
    updateRSUList(data.rsus);
    document.getElementById('rsuCount').textContent = data.count;
});

socket.on('rsu_data_received', (data) => {
    addLogEntry(`Data from ${data.rsu_name}: ${data.vehicle_count} vehicles (Total: ${data.total_data_points} collections)`, 'info');
    document.getElementById('rsuDataCount').textContent = data.total_data_points;
});

// Update UI functions
function updateConnectionStatus(connected) {
    const dot = connectionIndicatorEl.querySelector('.status-dot');
    if (connected) {
        dot.className = 'status-dot online';
        connectionStatusEl.textContent = 'Online';
        connectBtn.disabled = true;
        disconnectBtn.disabled = false;
        trainBtn.disabled = false;
        testBtn.disabled = false;
    } else {
        dot.className = 'status-dot offline';
        connectionStatusEl.textContent = 'Offline';
        connectBtn.disabled = false;
        disconnectBtn.disabled = true;
        trainBtn.disabled = true;
        testBtn.disabled = true;
        sendModelBtn.disabled = true;
    }
}

function updateStatus(status) {
    serverNameEl.textContent = status.name;
    serverStatusEl.textContent = formatStatus(status.status);
    trainDatasetSizeEl.textContent = `${status.train_dataset_size.toLocaleString()} records`;
    testDatasetSizeEl.textContent = `${status.test_dataset_size.toLocaleString()} records`;
    modelVersionEl.textContent = `v${status.model_version || 0}`;
    updateConnectionStatus(status.connected);
    
    // Update current metrics
    currentEpochEl.textContent = status.current_epoch;
    currentLossEl.textContent = status.current_loss.toFixed(4);
    currentAccuracyEl.textContent = (status.current_accuracy * 100).toFixed(2) + '%';
    
    // Update test metrics if available
    if (status.test_accuracy > 0) {
        testLossEl.textContent = status.test_loss.toFixed(4);
        testAccuracyEl.textContent = (status.test_accuracy * 100).toFixed(2) + '%';
    }
    
    // Enable/disable buttons based on status
    if (status.training_active) {
        trainBtn.disabled = true;
        testBtn.disabled = true;
        sendModelBtn.disabled = true;
    } else {
        // Training not active - check if model is trained and can be sent
        const modelTrained = status.status === 'trained' || status.status === 'tested' || status.status === 'model_sent';
        if (modelTrained && status.connected) {
            sendModelBtn.disabled = false;
        }
    }
}

function updateTrainingProgress(data) {
    currentEpochEl.textContent = data.epoch;
    currentLossEl.textContent = data.loss.toFixed(4);
    currentAccuracyEl.textContent = (data.accuracy * 100).toFixed(2) + '%';
}

function addLogEntry(message, level = 'info', timestamp = null) {
    const time = timestamp || new Date().toLocaleTimeString();
    const logEntry = document.createElement('div');
    logEntry.className = `console-line ${level}`;
    logEntry.innerHTML = `
        <span class="console-prefix">[${level.toUpperCase()}]</span>
        <span class="console-text">${message}</span>
    `;
    logsContainerEl.insertBefore(logEntry, logsContainerEl.firstChild);
    
    // Keep only last 50 entries
    while (logsContainerEl.children.length > 50) {
        logsContainerEl.removeChild(logsContainerEl.lastChild);
    }
}

function formatStatus(status) {
    const statusMap = {
        'idle': 'Standby',
        'training': 'Processing',
        'weights_submitted': 'Weights Uploaded',
        'model_updated': 'Build Updated',
        'disconnected': 'Offline'
    };
    return statusMap[status] || status;
}

function updateRSUList(rsus) {
    const rsuGrid = document.getElementById('rsuGrid');
    
    if (!rsus || rsus.length === 0) {
        rsuGrid.innerHTML = `
            <div class="empty-state">
                <p>No RSUs connected</p>
                <p class="hint">Waiting for RSU stations to establish connection</p>
            </div>
        `;
        return;
    }

    rsuGrid.innerHTML = rsus.map(rsu => `
        <div class="rsu-card">
            <div class="rsu-header">
                <div class="rsu-name">${rsu.rsu_name}</div>
                <div class="rsu-badge">Active</div>
            </div>
            <div class="rsu-info">
                <div>🚗 Vehicles: ${rsu.vehicle_count || 0}</div>
                <div>📊 Data Received: ${rsu.data_received || 0}</div>
                <div>🕒 Connected: ${new Date(rsu.connected_at * 1000).toLocaleTimeString()}</div>
            </div>
        </div>
    `).join('');
}

async function fetchRSUs() {
    try {
        const response = await fetch('/api/rsus');
        const data = await response.json();
        
        updateRSUList(data.rsus);
        document.getElementById('rsuCount').textContent = data.count;
        document.getElementById('rsuDataCount').textContent = data.total_data_collected;
    } catch (error) {
        console.error('Error fetching RSUs:', error);
    }
}

// Fetch current status
async function fetchStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        updateStatus(data);
        
        // Load existing logs
        if (data.logs && data.logs.length > 0) {
            logsContainerEl.innerHTML = '';
            data.logs.forEach(log => {
                addLogEntry(log.message, log.level, log.timestamp);
            });
        }
    } catch (error) {
        console.error('Error fetching status:', error);
    }
}

// Button handlers
connectBtn.addEventListener('click', () => {
    const url = mainServerUrlInput.value.trim();
    socket.emit('manual_connect', { url: url });
    if (url) {
        addLogEntry(`Connecting to ${url}...`, 'warning');
    } else {
        addLogEntry('Connecting to main server (using default: main-server:5000)...', 'warning');
    }
});

disconnectBtn.addEventListener('click', () => {
    socket.emit('manual_disconnect');
    addLogEntry('Disconnecting from main server...', 'warning');
});

trainBtn.addEventListener('click', () => {
    const epochs = parseInt(epochsInput.value) || 10;
    const learningRate = parseFloat(learningRateInput.value) || 0.01;
    
    socket.emit('train_model', {
        epochs: epochs,
        learning_rate: learningRate
    });
    
    addLogEntry(`Starting training: ${epochs} epochs, LR=${learningRate}`, 'warning');
    trainBtn.disabled = true;
    testBtn.disabled = true;
    sendModelBtn.disabled = true;
});

testBtn.addEventListener('click', () => {
    socket.emit('test_model');
    addLogEntry('Starting model testing...', 'warning');
    testBtn.disabled = true;
    trainBtn.disabled = true;
});

sendModelBtn.addEventListener('click', () => {
    socket.emit('send_model');
    addLogEntry('Sending model to main server...', 'warning');
    sendModelBtn.disabled = true;
    trainBtn.disabled = true;
});

// Initialize
fetchStatus();
fetchRSUs();

// Fetch status immediately and periodically
setInterval(fetchStatus, 3000);
setInterval(fetchRSUs, 4000);
