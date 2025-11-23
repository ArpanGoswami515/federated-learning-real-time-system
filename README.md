# Federated Learning Platform

A modern distributed machine learning platform using Docker, WebSockets, and federated learning principles. This application consists of a main server that coordinates training across multiple local servers, each maintaining their own private datasets.

## 🏗️ Architecture

### Main Server
- **Purpose**: Coordinates federated learning across multiple local servers
- **Technology**: Python Flask + Flask-SocketIO
- **Frontend**: HTML, CSS, JavaScript
- **Features**:
  - WebSocket-based real-time communication
  - Dashboard showing connected servers
  - Training orchestration and model aggregation
  - Activity monitoring and logging

### Local Server
- **Purpose**: Performs local training on private datasets
- **Technology**: Python Flask + Flask-SocketIO + python-socketio (client)
- **Frontend**: HTML, CSS, JavaScript with Chart.js
- **Features**:
  - WebSocket client connection to main server
  - Simulated local training
  - Real-time metrics visualization
  - Training progress tracking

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

### 1. Start Training

1. Open the Main Server dashboard (http://localhost:5000)
2. Wait for local servers to connect (they auto-connect on startup)
3. Configure training parameters:
   - Training Round number
   - Number of epochs
   - Learning rate
4. Click "Start Global Training"

### 2. Monitor Progress

- **Main Server Dashboard**: Shows all connected servers, training status, and aggregated results
- **Local Server Dashboard**: Shows individual training progress, metrics charts, and connection status

### 3. Federated Learning Flow

1. Main server broadcasts training command to all connected local servers
2. Each local server trains on its private dataset
3. Local servers send model weights back to main server
4. Main server aggregates weights (federated averaging)
5. Updated global model is sent back to local servers
6. Process repeats for multiple rounds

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
- ✅ WebSocket-based server for multiple connections
- ✅ Real-time server status monitoring
- ✅ Training orchestration
- ✅ Model aggregation (simulated)
- ✅ Activity logging
- ✅ Modern, responsive UI

### Local Server
- ✅ WebSocket client connection
- ✅ Simulated training process
- ✅ Real-time metrics (loss, accuracy)
- ✅ Interactive charts (Chart.js)
- ✅ Progress visualization
- ✅ Connection management

## 🔮 Future Enhancements

- [ ] Real machine learning model implementation
- [ ] Actual federated averaging algorithm
- [ ] Support for different ML frameworks (TensorFlow, PyTorch)
- [ ] Authentication and security
- [ ] Model versioning
- [ ] Advanced aggregation strategies
- [ ] Differential privacy
- [ ] Client selection algorithms
- [ ] Performance metrics and analytics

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

## 📝 License

This project is for educational and research purposes.

## 👥 Contributing

Feel free to submit issues and enhancement requests!
