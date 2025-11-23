# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Start the Application
```bash
docker-compose up --build
```

### Step 2: Open Dashboards
- **Main Server Dashboard**: http://localhost:5000
- **Local Server 1**: http://localhost:5001
- **Local Server 2**: http://localhost:5002
- **Local Server 3**: http://localhost:5003

### Step 3: Start Training
1. Go to Main Server Dashboard (http://localhost:5000)
2. Wait for local servers to connect (should happen automatically)
3. Click "Start Global Training" button
4. Watch the federated learning in action!

## 📊 What to Expect

- Local servers will automatically connect to the main server
- Each local server simulates training on private data
- Main server aggregates model updates
- Real-time metrics displayed on all dashboards

## 🛑 Stop the Application
```bash
docker-compose down
```

---

For detailed documentation, see [README.md](README.md)
