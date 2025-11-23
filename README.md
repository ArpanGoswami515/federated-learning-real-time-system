# Federated Learning Real-Time System

A distributed machine learning platform built with Docker, WebSockets, and federated learning principles. The system features a main coordination server and multiple local training servers, each processing their own private datasets while contributing to a shared global model through federated averaging.

## 🏗️ Architecture

### Main Server
- **Purpose**: Coordinates federated learning across multiple local servers
- **Technology**: Python, Flask, Flask-SocketIO
- **Frontend**: HTML, CSS, JavaScript
- **Features**:
  - Real-time bidirectional communication via WebSockets
  - Dashboard displaying connected servers and their status
  - Training orchestration and model weight aggregation
  - Activity monitoring and comprehensive logging
  - Persistent server identification using UUID
  - Automatic reconnection handling

### Local Server
- **Purpose**: Performs local training on private datasets
- **Technology**: Python, Flask, Flask-SocketIO, python-socketio (client)
- **Frontend**: HTML, CSS, JavaScript
- **Features**:
  - Dual WebSocket system (client for main server, server for frontend)
  - Independent model training with configurable parameters
  - Real-time metrics tracking (loss, accuracy, epochs)
  - Manual and automatic connection management
  - Model weight transmission to main server
  - Live status updates and activity logs

## 📋 Prerequisites

- Docker and Docker Compose installed
- Ports 5000-5003 available

## 🚀 Quick Start

### Option 1: Using Docker Compose (Recommended)

1. **Clone or navigate to the project directory**:
   ```bash
   cd e:\research\docker
   ```

2. **Start all services** (Main server + 3 local servers):
   ```bash
   docker-compose up --build
   ```

3. **Access the dashboards**:
   - Main Server: http://localhost:5000
   - Local Server 1 (Alpha): http://localhost:5001
   - Local Server 2 (Beta): http://localhost:5002
   - Local Server 3 (Gamma): http://localhost:5003

4. **Stop all services**:
   ```bash
   docker-compose down
   ```

### Option 2: Running Individual Servers

#### Main Server

```bash
cd main-server
docker build -t federated-main-server .
docker run -p 5000:5000 federated-main-server
```

#### Local Server

```bash
cd local-server
docker build -t federated-local-server .
docker run -p 5001:5001 -e MAIN_SERVER_URL=http://host.docker.internal:5000 federated-local-server
```

### Option 3: Development Mode (Without Docker)

#### Main Server

```bash
cd main-server/backend
pip install -r requirements.txt
python app.py
```

Access at: http://localhost:5000

#### Local Server

```bash
cd local-server/backend
pip install -r requirements.txt
python app.py
```

Access at: http://localhost:5001

**Note**: When running locally, update the WebSocket URLs in the frontend JavaScript files to use `localhost` instead of container names.

## 📊 How to Use

### 1. Training on Local Servers

1. Open a Local Server dashboard (e.g., http://localhost:5001)
2. Verify connection to main server (auto-connects on startup)
3. Configure training parameters:
   - Number of epochs
   - Learning rate
4. Click "Train Model" to start local training
5. Click "Test Model" to evaluate the trained model
6. Click "Send Model to Global" to submit weights to the main server

### 2. Global Model Coordination

1. Open the Main Server dashboard (http://localhost:5000)
2. Monitor all connected servers and their training status
3. Configure global training parameters:
   - Training round number
   - Number of epochs
   - Learning rate
4. Click "Start Global Training" to initiate coordinated training
5. Main server aggregates received model weights
6. Updated global model is distributed back to local servers

### 3. Monitoring Progress

- **Main Server Dashboard**: Displays all connected servers, aggregated training metrics, and global model status
- **Local Server Dashboard**: Shows individual training progress, current metrics, and connection status with real-time updates

## 🐳 Docker Configuration

### Scaling Local Servers

To add more local servers, edit `docker-compose.yml`:

```yaml
local-server-4:
  build:
    context: ./local-server
    dockerfile: Dockerfile
  container_name: federated-local-server-4
  ports:
    - "5004:5001"
  environment:
    - MAIN_SERVER_URL=http://main-server:5000
    - SERVER_NAME=LocalServer-Delta
  networks:
    - federated-network
  depends_on:
    - main-server
```

Then restart:
```bash
docker-compose up --build
```

### Environment Variables

#### Main Server
- `PYTHONUNBUFFERED=1`: Ensures real-time logging

#### Local Server
- `MAIN_SERVER_URL`: URL of the main server (default: http://main-server:5000)
- `SERVER_NAME`: Custom name for the local server

## 🔧 Configuration

### WebSocket Ports
- Main Server: 5000
- Local Servers: 5001, 5002, 5003, etc.

### Customizing Training Parameters

Edit the frontend forms or backend code to adjust:
- Number of training epochs
- Learning rate
- Model architecture
- Dataset sizes

## 📁 Project Structure

```
docker/
├── main-server/
│   ├── backend/
│   │   ├── app.py              # Flask + SocketIO server
│   │   └── requirements.txt
│   ├── frontend/
│   │   ├── index.html          # Dashboard UI
│   │   ├── styles.css          # Styling
│   │   └── script.js           # WebSocket client + UI logic
│   └── Dockerfile
├── local-server/
│   ├── backend/
│   │   ├── app.py              # Flask server + SocketIO client
│   │   └── requirements.txt
│   ├── frontend/
│   │   ├── index.html          # Dashboard UI
│   │   ├── styles.css          # Styling
│   │   └── script.js           # WebSocket client + charts
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🎯 Features

### Main Server
- ✅ WebSocket-based server supporting multiple concurrent connections
- ✅ Real-time server status monitoring with automatic updates
- ✅ Coordinated training orchestration across distributed servers
- ✅ Model weight aggregation using federated averaging
- ✅ Comprehensive activity logging with timestamps
- ✅ Persistent server identification via UUID
- ✅ Automatic reconnection detection and handling
- ✅ Modern, responsive dashboard UI
- ✅ Device count tracking and management

### Local Server
- ✅ Dual WebSocket architecture (client and server)
- ✅ Independent model training with background thread execution
- ✅ Real-time metrics broadcasting (loss, accuracy, epoch progress)
- ✅ Manual connection controls with custom main server URL support
- ✅ Automatic and manual model weight submission
- ✅ Training and testing capabilities
- ✅ Live status synchronization
- ✅ Interactive dashboard with control buttons
- ✅ Persistent client identification for reconnection

## 🔧 Technical Stack

### Frontend
- **HTML5**: Structure and layout for dashboard interfaces
- **CSS3**: Responsive styling and modern UI design
- **JavaScript (ES6+)**: Client-side logic, WebSocket handling, and dynamic UI updates
- **Socket.IO Client**: Real-time bidirectional communication with backend servers

### Backend
- **Python 3.11**: Core programming language
- **Flask**: Lightweight web framework for REST API and static file serving
- **Flask-SocketIO**: WebSocket server implementation for real-time communication
- **python-socketio**: WebSocket client library for local-to-main server communication
- **Threading**: Background execution for training processes

### Infrastructure
- **Docker**: Containerization for isolated, reproducible environments
- **Docker Compose**: Multi-container orchestration and service management
- **Health Checks**: Automatic service availability monitoring

### Development Tools
- **Visual Studio Code**: Primary IDE for development and debugging
- **Git**: Version control and collaboration

## 🔮 System Capabilities

- **Distributed Training**: Multiple local servers train independently on private datasets
- **Federated Averaging**: Main server aggregates model weights from all participants
- **Real-Time Communication**: Instant updates across all servers using WebSocket protocol
- **Scalable Architecture**: Easy addition of new local servers via Docker Compose configuration
- **Persistent Connections**: UUID-based identification prevents duplicate server registration
- **Background Processing**: Non-blocking training execution with progress streaming
- **Manual Controls**: Train, test, and send model operations with user-triggered actions
- **Automatic Coordination**: Global training commands broadcast to all connected servers simultaneously

## 🐛 Troubleshooting

### Local servers can't connect to main server

**Solution**: Ensure all services are on the same Docker network. When using docker-compose, this is handled automatically.

### Port conflicts

**Solution**: Change port mappings in `docker-compose.yml`:
```yaml
ports:
  - "5010:5000"  # Change 5010 to any available port
```

### WebSocket connection errors

**Solution**: Check that:
1. Main server is running and accessible
2. Firewall allows WebSocket connections
3. URLs in frontend code match your deployment

### Training button stays disabled

**Solution**: Ensure the server is connected to the main server. The training button is only enabled when a successful connection is established.

### "Send Model to Global" button greyed out

**Solution**: This button activates only after completing training or testing. The system automatically enables it when the model is ready to be sent.

## 📝 License

This project is for educational and research purposes.
