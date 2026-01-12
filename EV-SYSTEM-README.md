# Electric Vehicle Federated Learning System

## Architecture Overview

This system implements a **three-tier federated learning architecture** for electric vehicle (EV) route optimization:

```
Vehicles → RSUs → Local Servers → Global Server → Distribution Back
```

### System Components

#### 1. **RSU (Road Side Units)** - Port 6001-6006
- Collect real-time data from multiple electric vehicles
- Aggregate vehicle telemetry (speed, battery, location, traffic, route efficiency)
- Transmit aggregated data to assigned local servers
- Receive and distribute optimal route recommendations back to vehicles

**RSU Distribution:**
- Local Server 1 (Alpha): RSU-Alpha-01 (6001), RSU-Alpha-02 (6002)
- Local Server 2 (Beta): RSU-Beta-01 (6003), RSU-Beta-02 (6004)
- Local Server 3 (Gamma): RSU-Gamma-01 (6005), RSU-Gamma-02 (6006)

#### 2. **Local Servers (Edge Nodes)** - Port 5001-5003
- Receive aggregated vehicle data from multiple RSUs
- Train route optimization models using RSU data
- Send trained model weights to global server
- Receive global optimized model
- Generate and distribute optimal routes back to RSUs

#### 3. **Global Server (Coordinator)** - Port 5000
- Coordinates federated learning across all local servers
- Aggregates model weights using federated averaging
- Validates global route optimization model
- Distributes updated models back to local servers

## Data Flow

### Training Phase:
1. **Vehicles** → Generate telemetry data (speed, battery, location, efficiency)
2. **RSUs** → Collect and aggregate vehicle data
3. **RSUs** → Transmit to assigned **Local Server**
4. **Local Servers** → Train using RSU data
5. **Local Servers** → Send model weights to **Global Server**
6. **Global Server** → Aggregate weights (FedAvg)
7. **Global Server** → Distribute global model to **Local Servers**

### Route Distribution Phase:
1. **Local Servers** → Generate optimal routes using trained model
2. **Local Servers** → Send routes to connected **RSUs**
3. **RSUs** → Distribute optimal routes to **Vehicles**

## Quick Start

### Start All Services
```bash
docker-compose up --build
```

### Access Interfaces

**Global Server:**
- URL: http://localhost:5000
- Purpose: View all edge nodes, initiate training, aggregate models

**Local Servers:**
- Alpha: http://localhost:5001
- Beta: http://localhost:5002
- Gamma: http://localhost:5003
- Purpose: Monitor RSUs, view vehicle data, execute training

**RSU Stations:**
- RSU-Alpha-01: http://localhost:6001
- RSU-Alpha-02: http://localhost:6002
- RSU-Beta-01: http://localhost:6003
- RSU-Beta-02: http://localhost:6004
- RSU-Gamma-01: http://localhost:6005
- RSU-Gamma-02: http://localhost:6006
- Purpose: Monitor connected vehicles, transmit data, view routes

## Usage Workflow

### 1. RSU Operation
1. Open an RSU interface (e.g., http://localhost:6001)
2. Click **"Start Data Collection"** to begin monitoring vehicles
3. View simulated vehicle data (speed, battery, location, efficiency)
4. Click **"Transmit to Local Server"** to send aggregated data

### 2. Local Server Training
1. Open a Local Server interface (e.g., http://localhost:5001)
2. Monitor RSU connections in "Connected RSU Stations" section
3. Configure training parameters (iterations, step factor)
4. Click **"Execute Training"** to train on RSU data
5. After training, click **"Upload Weights"** to send to global server

### 3. Global Coordination
1. Open Global Server interface (http://localhost:5000)
2. Monitor all connected edge nodes in "Edge Node Registry"
3. Click **"Start Route Learning"** to initiate coordinated training
4. Click **"Aggregate Routes"** to combine models using FedAvg
5. Click **"Validate Routes"** to test global model
6. Click **"Distribute to Edge"** to send optimized model back

### 4. Route Distribution
- After global model distribution, Local Servers automatically:
  - Generate optimal routes for vehicles
  - Send routes to connected RSUs
- RSUs display received optimal routes in "Optimal Route Updates"

## System Features

### RSU Capabilities
- **Vehicle Simulation**: 5-15 simulated EVs per RSU
- **Real-time Monitoring**: Live vehicle telemetry updates
- **Data Aggregation**: Statistics on avg speed, battery, efficiency, traffic
- **Route Reception**: Receive and display optimal routes

### Local Server Capabilities
- **Multi-RSU Management**: Handle 2+ RSUs simultaneously
- **Data Integration**: Aggregate data from all connected RSUs
- **Route Optimization**: Train models on vehicle behavior patterns
- **Route Generation**: Create optimal routes based on trained model

### Global Server Capabilities
- **Federated Aggregation**: Combine models from multiple edge nodes
- **Route Validation**: Test aggregated route intelligence
- **Centralized Monitoring**: View all edge nodes and RSUs
- **Model Distribution**: Push updates to entire network

## Vehicle Data Metrics

Each vehicle generates:
- **Speed**: 20-120 km/h
- **Battery Level**: 20-100%
- **Location**: GPS coordinates (lat/lon)
- **Traffic Density**: Low, Medium, High
- **Route Efficiency**: 60-95%

## Technology Stack

### Backend
- **Python 3.11**: Core language
- **Flask**: Web framework
- **Flask-SocketIO**: Real-time bidirectional communication
- **python-socketio**: Client library for RSU→Local Server connections

### Frontend
- **HTML5/CSS3**: Structure and styling
- **JavaScript (ES6+)**: Client logic
- **Socket.IO Client**: Real-time updates

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **Bridge Network**: Inter-container communication

## Scaling

### Add More RSUs
To add RSUs to a local server, edit `docker-compose.yml`:

```yaml
rsu-1-3:
  build:
    context: ./rsu-server
    dockerfile: Dockerfile
  container_name: ev-rsu-1-3
  ports:
    - "6007:5001"
  environment:
    - LOCAL_SERVER_URL=http://local-server-1:5001
    - RSU_NAME=RSU-Alpha-03
  networks:
    - federated-network
  depends_on:
    - local-server-1
```

### Add More Local Servers
Follow the existing pattern in `docker-compose.yml` with new ports and RSU assignments.

## Network Architecture

```
┌─────────────────────────────────────────────┐
│         Global Server (Port 5000)           │
│      (EV Route Optimization Hub)            │
└────────────────┬────────────────────────────┘
                 │
        ┌────────┴────────┬────────────┐
        │                 │            │
   ┌────▼────┐      ┌────▼────┐  ┌───▼────┐
   │ Local-1 │      │ Local-2 │  │Local-3 │
   │  5001   │      │  5002   │  │ 5003   │
   └─┬───┬───┘      └─┬───┬───┘  └─┬──┬───┘
     │   │            │   │        │  │
   ┌─▼┐ ┌▼─┐       ┌─▼┐ ┌▼─┐   ┌─▼┐┌▼─┐
   │RSU││RSU│       │RSU││RSU│   │RSU││RSU│
   │6001││6002│     │6003││6004│ │6005││6006│
   └─┬─┘└─┬─┘       └─┬─┘└─┬─┘   └─┬─┘└─┬─┘
     │    │           │    │       │    │
    EVs  EVs         EVs  EVs     EVs  EVs
   (5-15 vehicles per RSU)
```

## Troubleshooting

### RSU Not Connecting to Local Server
- Check LOCAL_SERVER_URL environment variable
- Verify local server is running: `docker ps`
- Check logs: `docker logs ev-rsu-1-1`

### Local Server Not Receiving Data
- Ensure RSUs have started data collection
- Verify RSU has transmitted data (check RSU console)
- Check local server RSU list for connections

### No Route Updates Received
- Verify global model has been distributed
- Check local server has completed training
- View local server console for route generation logs

## Development

### Modify Vehicle Data
Edit `rsu-server/backend/app.py`, function `simulate_vehicle()`

### Change Training Algorithm
Edit `local-server/backend/app.py`, function `simulate_training()`

### Customize Route Generation
Edit `local-server/backend/app.py`, function `generate_and_send_routes_to_rsus()`

## License

Educational and research purposes.
