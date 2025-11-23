# Federated Learning System - Quick Start Guide

## 🚀 Quick Start (5 Minutes)

### Step 1: Start the System
```bash
cd e:\research\docker
docker-compose up --build
```

Wait for all containers to be healthy (~30 seconds).

### Step 2: Open Dashboards
Open 4 browser tabs:
- **Main Server**: http://localhost:5000
- **Local Server 1**: http://localhost:5001
- **Local Server 2**: http://localhost:5002
- **Local Server 3**: http://localhost:5003

### Step 3: Connect Local Servers
On each local server tab (5001, 5002, 5003):
1. Click **"Connect to Main Server"** button
2. Wait for green "Connected" indicator
3. See assigned name (Server-1, Server-2, Server-3)

✅ Main server should show "3 Connected Servers"

### Step 4: Train Local Models
On each local server tab:
1. Keep default settings (10 epochs, 0.01 learning rate)
2. Click **"🏋️ Train Model"**
3. Watch training progress (10 epochs × 1.5s = ~15 seconds)
4. See metrics improve in real-time

✅ All 3 servers should show "Training complete!"

### Step 5: Send Models to Global Server
On each local server tab:
1. Click **"📤 Send Model to Global"**
2. See confirmation: "Model sent to main server successfully"

✅ Main server should show "Received Models: 3/3"

### Step 6: Aggregate Models (FedAvg)
On main server tab:
1. Wait for message: "All 3 servers submitted models"
2. Click **"🔄 Aggregate Models"**
3. Watch FedAvg algorithm run (~2 seconds)
4. See "Global Model Version: v1"

✅ Logs show aggregation with weight factors

### Step 7: Test Global Model
On main server tab:
1. Click **"🧪 Test Global Model"**
2. Wait ~2 seconds
3. See test results: "Global Test Accuracy: ~85%"

✅ Global accuracy displayed in stats card

### Step 8: Distribute to Local Servers
On main server tab:
1. Click **"📤 Distribute Global Model"**
2. See "Global model distributed to all 3 servers"

On local server tabs:
✅ Each shows "Model Version: v1" and "Received global model"

---

## 🎯 What Just Happened?

You completed one full federated learning round:
1. **Local Training**: Each server trained on its own private data (500-2000 samples)
2. **Model Sharing**: Trained models sent to global server
3. **Aggregation**: Global server averaged models weighted by dataset size
4. **Testing**: Global model tested on server's test data
5. **Distribution**: Updated global model sent back to all local servers

**Result**: A model trained on combined knowledge from all servers without sharing raw data!

---

## 📊 What to Watch

### Local Server Dashboard
- **Training Progress**: Loss decreases, accuracy increases
- **Metrics**: Real-time epoch updates
- **Logs**: Detailed training/testing events
- **Model Version**: Increments when global model received

### Main Server Dashboard
- **Connected Servers**: Should show 3
- **Received Models**: Counts models from local servers
- **Activity Logs**: Shows all FL events
- **Global Model Stats**: Version and test accuracy

---

## 🔄 Run Another Round (Optional)

Want to see federated learning improve over rounds?

### On Local Servers:
1. Click **"🧪 Test Model"** to see global model performance on local test data
2. Click **"🏋️ Train Model"** again (now training starts from global model)
3. Click **"📤 Send Model to Global"**

### On Main Server:
1. Click **"🔄 Aggregate Models"** (creates v2)
2. Click **"🧪 Test Global Model"** (compare with v1 accuracy)
3. Click **"📤 Distribute Global Model"**

**Expected**: Global model accuracy improves with each round!

---

## 🛑 Stop the System
```bash
docker-compose down
```

---

## 🎓 Learn More

Read the full guide: `FEDERATED-LEARNING-GUIDE.md`

Topics covered:
- Complete workflow explanation
- Control panel details
- FedAvg algorithm
- Troubleshooting
- Production enhancements

---

## ✨ Key Features

✅ **Simulated Datasets**: Each server has different data sizes (heterogeneous FL)  
✅ **Real-time Monitoring**: Watch training/testing metrics live  
✅ **FedAvg Algorithm**: Proper weighted averaging implementation  
✅ **User Control**: Manual control of every FL step  
✅ **Detailed Logs**: Emoji-tagged logs for easy reading  
✅ **Model Versioning**: Track global model evolution  
✅ **Complete Workflow**: Train → Send → Aggregate → Test → Distribute  

---

## 🐛 Common Issues

**"Can't connect"**: Make sure main server is running first (docker-compose up)  
**"Training not starting"**: Verify green "Connected" indicator  
**"Can't aggregate"**: All 3 servers must send models first  
**"Buttons disabled"**: Normal - buttons enable/disable based on workflow state  

---

## 📝 Example Log Sequence

```
[Main Server]
🟢 Server-1 connected (Train: 1523, Test: 312 samples)
🟢 Server-2 connected (Train: 897, Test: 189 samples)
🟢 Server-3 connected (Train: 1654, Test: 421 samples)
🚀 Starting training round on 3 servers...
📥 Received model from Server-1 (Samples: 1523, Acc: 0.9234)
📥 Received model from Server-2 (Samples: 897, Acc: 0.9156)
📥 Received model from Server-3 (Samples: 1654, Acc: 0.9312)
✅ All 3 servers submitted models. Ready for aggregation!
🔄 Starting FedAvg aggregation with 3 models...
  • Server-1: weight=0.3702 (1523 samples)
  • Server-2: weight=0.2180 (897 samples)
  • Server-3: weight=0.4018 (1654 samples)
✅ Aggregation complete! Global model version: 1, Avg local acc: 0.9234
🧪 Testing global model (v1) on test dataset (542 samples)...
✅ Global model test complete! Test Loss: 0.4521, Test Acc: 0.8734
📤 Distributing global model (v1) to 3 servers...
  ✓ Sent to Server-1
  ✓ Sent to Server-2
  ✓ Sent to Server-3
✅ Global model distributed to all 3 servers
```

---

Enjoy exploring federated learning! 🎉
