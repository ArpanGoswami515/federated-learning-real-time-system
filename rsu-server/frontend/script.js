// Connect to RSU backend
const socket = io();

// DOM elements
const rsuNameEl = document.getElementById('rsuName');
const linkStatusEl = document.getElementById('linkStatus');
const linkStatusTextEl = document.getElementById('linkStatusText');
const vehicleCountEl = document.getElementById('vehicleCount');
const dataCollectedEl = document.getElementById('dataCollected');
const rsuStatusEl = document.getElementById('rsuStatus');
const vehiclesGridEl = document.getElementById('vehiclesGrid');
const routesContainerEl = document.getElementById('routesContainer');
const consoleOutputEl = document.getElementById('consoleOutput');
const localServerUrlInput = document.getElementById('localServerUrl');
const connectBtn = document.getElementById('connectBtn');
const startCollectionBtn = document.getElementById('startCollectionBtn');
const stopCollectionBtn = document.getElementById('stopCollectionBtn');
const transmitBtn = document.getElementById('transmitBtn');

// Socket event handlers
socket.on('connect', () => {
    console.log('Connected to RSU backend');
    fetchStatus();
});

socket.on('name_updated', (data) => {
    rsuNameEl.textContent = data.name;
});

socket.on('local_connection_changed', (data) => {
    updateLocalConnectionStatus(data.connected);
});

socket.on('log_update', (data) => {
    addConsoleEntry(data.message, data.level);
});

socket.on('vehicles_updated', (data) => {
    vehicleCountEl.textContent = data.count;
    updateVehiclesGrid(data.vehicles);
});

socket.on('vehicle_data_update', (data) => {
    dataCollectedEl.textContent = data.total_collected;
    updateVehicleCard(data.vehicle);
});

socket.on('status_changed', (data) => {
    rsuStatusEl.textContent = data.status.toUpperCase();
    updateButtons(data.status);
});

socket.on('routes_updated', (data) => {
    addConsoleEntry(`Received ${data.route_count || 0} optimal route updates`, 'success');
    updateRoutesDisplay(data.routes);
});

// UI Update functions
function updateLocalConnectionStatus(connected) {
    const dot = linkStatusEl.querySelector('.status-dot');
    if (connected) {
        dot.className = 'status-dot online';
        linkStatusTextEl.textContent = 'Online';
        transmitBtn.disabled = false;
    } else {
        dot.className = 'status-dot offline';
        linkStatusTextEl.textContent = 'Offline';
        transmitBtn.disabled = true;
    }
}

function updateButtons(status) {
    if (status === 'collecting') {
        startCollectionBtn.disabled = true;
        stopCollectionBtn.disabled = false;
    } else {
        startCollectionBtn.disabled = false;
        stopCollectionBtn.disabled = true;
    }
}

function updateVehiclesGrid(vehicles) {
    if (!vehicles || vehicles.length === 0) {
        vehiclesGridEl.innerHTML = `
            <div class="empty-state">
                <p>No vehicles detected...</p>
                <p class="hint">Start data collection to monitor vehicles</p>
            </div>
        `;
        return;
    }

    vehiclesGridEl.innerHTML = vehicles.map(vehicle => `
        <div class="vehicle-card" id="vehicle-${vehicle.vehicle_id}">
            <div class="vehicle-header">
                <div class="vehicle-id">${vehicle.vehicle_id}</div>
                <div class="vehicle-badge">${vehicle.traffic_density}</div>
            </div>
            <div class="vehicle-info">
                <div>⚡ Speed: ${vehicle.speed} km/h</div>
                <div>🔋 Battery: ${vehicle.battery_level}%</div>
                <div>📍 Lat: ${vehicle.location.lat}, Lon: ${vehicle.location.lon}</div>
                <div>📊 Efficiency: ${(vehicle.route_efficiency * 100).toFixed(1)}%</div>
            </div>
        </div>
    `).join('');
}

function updateVehicleCard(vehicle) {
    const card = document.getElementById(`vehicle-${vehicle.vehicle_id}`);
    if (card) {
        card.querySelector('.vehicle-badge').textContent = vehicle.traffic_density;
        card.querySelector('.vehicle-info').innerHTML = `
            <div>⚡ Speed: ${vehicle.speed} km/h</div>
            <div>🔋 Battery: ${vehicle.battery_level}%</div>
            <div>📍 Lat: ${vehicle.location.lat}, Lon: ${vehicle.location.lon}</div>
            <div>📊 Efficiency: ${(vehicle.route_efficiency * 100).toFixed(1)}%</div>
        `;
    }
}

function updateRoutesDisplay(routes) {
    if (!routes || Object.keys(routes).length === 0) {
        routesContainerEl.innerHTML = `
            <div class="empty-state">
                <p>No route optimizations received</p>
            </div>
        `;
        return;
    }

    routesContainerEl.innerHTML = Object.entries(routes).map(([vehicleId, route]) => `
        <div class="route-item">
            <div class="route-header">🚗 ${vehicleId}</div>
            <div class="route-details">
                <div>Optimal Route: ${route.path || 'Route A → B → C'}</div>
                <div>Est. Time: ${route.estimated_time || 'N/A'}</div>
                <div>Efficiency Gain: ${route.efficiency_gain || 'N/A'}</div>
            </div>
        </div>
    `).join('');
}

function addConsoleEntry(message, level = 'info') {
    const logEntry = document.createElement('div');
    logEntry.className = `console-line ${level}`;
    logEntry.innerHTML = `
        <span class="console-prefix">[${level.toUpperCase()}]</span>
        <span class="console-text">${message}</span>
    `;
    consoleOutputEl.insertBefore(logEntry, consoleOutputEl.firstChild);
    
    // Keep only last 50 entries
    while (consoleOutputEl.children.length > 50) {
        consoleOutputEl.removeChild(consoleOutputEl.lastChild);
    }
}

// Fetch status
async function fetchStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        rsuNameEl.textContent = data.name;
        vehicleCountEl.textContent = data.vehicle_count;
        dataCollectedEl.textContent = data.total_data_collected;
        rsuStatusEl.textContent = data.status.toUpperCase();
        
        updateLocalConnectionStatus(data.connected_to_local);
        updateButtons(data.status);
        
        // Load logs
        if (data.logs && data.logs.length > 0) {
            consoleOutputEl.innerHTML = '';
            data.logs.forEach(log => {
                addConsoleEntry(log.message, log.level);
            });
        }
    } catch (error) {
        console.error('Error fetching status:', error);
    }
}

async function fetchVehicles() {
    try {
        const response = await fetch('/api/vehicles');
        const data = await response.json();
        
        vehicleCountEl.textContent = data.count;
        updateVehiclesGrid(data.vehicles);
    } catch (error) {
        console.error('Error fetching vehicles:', error);
    }
}

// Button handlers
connectBtn.addEventListener('click', () => {
    const url = localServerUrlInput.value.trim();
    socket.emit('connect_to_local', { url: url });
    addConsoleEntry(`Attempting connection to local server...`, 'info');
});

startCollectionBtn.addEventListener('click', () => {
    socket.emit('start_collection');
    addConsoleEntry('Starting continuous data collection from vehicles', 'info');
});

stopCollectionBtn.addEventListener('click', () => {
    socket.emit('stop_collection');
    addConsoleEntry('Stopping data collection', 'info');
});

transmitBtn.addEventListener('click', () => {
    socket.emit('transmit_data');
    addConsoleEntry('Transmitting aggregated data to local server', 'info');
});

// Initialize
fetchStatus();
fetchVehicles();

// Periodic updates
setInterval(fetchStatus, 5000);
setInterval(fetchVehicles, 3000);
