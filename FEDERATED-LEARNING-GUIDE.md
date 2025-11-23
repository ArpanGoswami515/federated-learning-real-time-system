# Federated Learning Simulation - User Guide

## Overview
This federated learning system simulates distributed machine learning with a main server (global) and multiple local servers. Each local server has its own training and test datasets, trains models locally, and sends them to the global server for aggregation using the FedAvg (Federated Averaging) algorithm.

## Architecture

### Main Server (Global Node)
- **Port**: 5000
- **Datasets**: Test dataset only (200-800 samples)
- **Responsibilities**:
  - Coordinate training across local servers
  - Receive trained models from local servers
  - Aggregate models using FedAvg (weighted by dataset size)
  - Test global model on test dataset
  - Distribute updated global model to local servers
  
### Local Servers
- **Ports**: 5001, 5002, 5003
- **Datasets**: 
  - Training dataset (500-2000 samples per server)
  - Test dataset (100-500 samples per server)
- **Responsibilities**:
  - Train local model on local training data
  - Test model on local test data
  - Send trained model to global server
  - Receive and apply global model updates

## Workflow: Complete Federated Learning Round

### Phase 1: Setup & Connection
1. Start all Docker containers:
   ```bash
   docker-compose up --build
   ```

2. Open browser tabs:
   - Main Server: `http://localhost:5000`
   - Local Server 1: `http://localhost:5001`
   - Local Server 2: `http://localhost:5002`
   - Local Server 3: `http://localhost:5003`

3. Connect local servers to main server:
   - On each local server dashboard, click **"Connect to Main Server"**
   - Watch the main server dashboard for connection confirmations
   - Each server will be assigned a unique name (Server-1, Server-2, Server-3)

### Phase 2: Local Training (Manual or Global Command)

#### Option A: Manual Training (Per Local Server)
On each local server dashboard:
1. Set training parameters:
   - **Epochs**: Number of training iterations (default: 10)
   - **Learning Rate**: Step size for gradient descent (default: 0.01)
2. Click **"🏋️ Train Model"**
3. Watch real-time training progress:
   - Epoch counter
   - Training loss (decreasing)
   - Training accuracy (increasing)
4. Logs show detailed epoch-by-epoch metrics

#### Option B: Centralized Training (From Main Server)
On main server dashboard:
1. Set training parameters (applied to all servers)
2. Click **"🚀 Start Training on All Servers"**
3. All connected servers will start training simultaneously
4. Main server shows aggregated activity logs

### Phase 3: Local Testing (Optional)
On each local server:
1. After training completes, click **"🧪 Test Model"**
2. Model is evaluated on local test dataset
3. Test metrics displayed:
   - Test Loss
   - Test Accuracy
4. Logs show test results

### Phase 4: Send Models to Global Server
On each local server:
1. After training, click **"📤 Send Model to Global"**
2. Model weights are transmitted to main server
3. Main server logs show:
   - Model received from Server-X
   - Number of samples
   - Final accuracy
4. Main server tracks received models count

### Phase 5: FedAvg Aggregation
On main server dashboard:
1. Wait until all servers have sent their models
   - "Received Models" counter shows progress
   - Log message: "✅ All X servers submitted models. Ready for aggregation!"
2. Click **"🔄 Aggregate Models"**
3. FedAvg algorithm runs:
   - Weights models by dataset size
   - Computes weighted average of all model parameters
   - Creates new global model version
4. Logs show:
   - Weight factor for each server
   - Aggregation completion
   - Global model version incremented

### Phase 6: Test Global Model
On main server dashboard:
1. After aggregation, click **"🧪 Test Global Model"**
2. Global model tested on main server's test dataset
3. Results displayed:
   - Global Test Accuracy (typically 75-92%)
   - Global Test Loss
4. Logs show detailed test metrics

### Phase 7: Distribute Global Model
On main server dashboard:
1. Click **"📤 Distribute Global Model"**
2. Global model sent to all connected local servers
3. Local servers receive and apply updated model
4. Each local server shows:
   - Model version updated
   - Log: "📥 Received global model"
   - Log: "✅ Global model applied"

### Phase 8: Next Round (Optional)
Local servers can now:
- **Test** the new global model on their local test data
- **Retrain** using the global model as starting point
- **Send** updated model back to global server

Repeat phases 2-7 for additional federated learning rounds.

## Control Panel Details

### Local Server Controls

#### Status Display
- **Server Name**: Assigned by main server (Server-1, Server-2, etc.)
- **Connection Status**: Connected/Disconnected indicator
- **Server Status**: Current activity (Idle, Training, Testing, etc.)
- **Train Dataset Size**: Number of samples for training
- **Test Dataset Size**: Number of samples for testing
- **Model Version**: Current model version number

#### Action Buttons
- **Connect to Main Server**: Establish WebSocket connection
- **Disconnect**: Close connection to main server
- **🏋️ Train Model**: Start local training
- **🧪 Test Model**: Evaluate model on local test data
- **📤 Send Model to Global**: Transmit trained model to main server

#### Metrics Display
- **Current Epoch**: Training progress
- **Training Loss**: Current loss value (lower is better)
- **Training Accuracy**: Current accuracy percentage
- **Test Loss**: Test evaluation loss
- **Test Accuracy**: Test evaluation accuracy
- **Progress Bar**: Visual training progress

### Main Server Controls

#### Statistics Dashboard
- **Connected Servers**: Number of active local servers
- **Received Models**: Number of models ready for aggregation
- **Global Model Version**: Current global model version
- **Global Test Accuracy**: Latest global model test accuracy

#### Federated Learning Controls

**1. Train Local Models**
- Set epochs and learning rate
- Click to trigger training on all connected servers
- Monitors training progress across all servers

**2. Aggregate Models (FedAvg)**
- Enabled when all servers have sent models
- Performs weighted averaging based on dataset sizes
- Creates new global model version

**3. Test & Distribute**
- **Test Global Model**: Evaluate aggregated model
- **Distribute Global Model**: Send to all local servers

#### Activity Logs
Real-time logs showing:
- Server connections/disconnections
- Training progress from all servers
- Model reception events
- Aggregation details
- Distribution confirmations

## Simulation Details

### Mock Datasets
- **Training Data**: Random features (10 dimensions), binary classification
- **Test Data**: Similar random distribution
- Each server has different dataset sizes for realistic heterogeneous federated learning

### Model Architecture (Simulated)
- 100 weight parameters (simulated neural network)
- Binary classification task
- Weights updated via simulated gradient descent

### Training Simulation
- Each epoch takes ~1.5 seconds
- Loss decreases from ~2.0 to ~0.01
- Accuracy improves from ~50% to ~95%
- Metrics shown in real-time

### Testing Simulation
- Takes ~2 seconds
- Test metrics slightly different from training (generalization)
- Results displayed immediately

### FedAvg Algorithm
```
For each weight parameter i:
    global_weight[i] = Σ(local_weight[i] × samples_j / total_samples)
    
Where:
    - local_weight[i]: Weight i from server j
    - samples_j: Dataset size of server j
    - total_samples: Sum of all dataset sizes
```

## Typical Usage Scenarios

### Scenario 1: Quick Single Round
1. Connect all 3 local servers
2. Train on each server (default 10 epochs)
3. Send all models to global
4. Aggregate on main server
5. Test global model
6. Distribute to local servers

**Total time**: ~5-7 minutes

### Scenario 2: Multi-Round Training
1. Perform Scenario 1
2. On local servers, test global model
3. Train again using global model as base
4. Send updated models
5. Aggregate again
6. Compare global model versions

**Benefit**: Shows improvement over multiple rounds

### Scenario 3: Controlled Comparison
1. Train only Server-1 and Server-2
2. Aggregate
3. Test global model → Record accuracy
4. Add Server-3's model
5. Aggregate again
6. Compare accuracies

**Benefit**: Shows impact of adding more data

## Log Messages Reference

### Local Server Logs
- `🚀 Starting training: X epochs...` - Training initiated
- `📊 Epoch X/Y: Loss=..., Acc=...` - Epoch progress
- `✅ Training complete!` - Training finished
- `🧪 Testing model...` - Testing started
- `✅ Testing complete!` - Test results ready
- `📤 Sending model to main server...` - Model transmission
- `✅ Model sent successfully` - Transmission confirmed
- `📥 Received global model` - Global model received
- `✅ Global model applied` - Model updated

### Main Server Logs
- `🟢 Server-X connected` - New server connected
- `🔴 Server-X disconnected` - Server disconnected
- `🚀 Starting training round...` - Training initiated
- `📥 Received model from Server-X` - Model received
- `✅ All X servers submitted models` - Ready to aggregate
- `🔄 Starting FedAvg aggregation...` - Aggregation started
- `✅ Aggregation complete!` - New global model ready
- `🧪 Testing global model...` - Testing global model
- `✅ Global model test complete!` - Test results available
- `📤 Distributing global model...` - Distribution started
- `✅ Global model distributed` - All servers updated

## Performance Expectations

### Training Metrics
- **Initial Loss**: ~1.5-2.0
- **Final Loss**: ~0.01-0.10
- **Initial Accuracy**: ~50-60%
- **Final Accuracy**: ~90-95%

### Global Model Performance
- **Test Accuracy**: Typically 75-92%
- **Improvement over local**: 5-15% better than single server
- **Convergence**: 2-3 rounds usually sufficient

## Troubleshooting

### Local Server Won't Connect
- Ensure main server is running and healthy
- Check Docker network connectivity
- Refresh browser and retry
- Check browser console for errors

### Training Not Starting
- Verify server is connected (green indicator)
- Check if training already in progress
- Ensure epochs/learning rate are valid numbers

### Can't Aggregate
- All servers must send models first
- Check "Received Models" matches "Connected Servers"
- If stuck, restart training round

### Model Not Distributing
- Ensure aggregation completed first
- At least one server must be connected
- Check network connectivity

## Technical Notes

### WebSocket Events
- Local → Main: `register_local_server`, `model_weights`, `manual_connect`
- Main → Local: `registration_confirmed`, `start_training`, `global_model_distribution`
- Main → Dashboard: `server_list_update`, `activity_log`, `aggregation_complete`

### Model Versioning
- Initial version: 0
- Increments with each aggregation
- Displayed on both main and local dashboards

### Data Privacy (In Real FL)
This simulation sends full model weights. In production:
- Use differential privacy
- Implement secure aggregation
- Add encryption for model transmission
- Consider gradient clipping

## Next Steps

### Enhancements for Production
1. **Real Datasets**: Replace mock data with actual ML datasets
2. **Real Models**: Implement actual neural networks (PyTorch/TensorFlow)
3. **Security**: Add authentication, encryption, secure aggregation
4. **Persistence**: Save models, training history, checkpoints
5. **Metrics**: Add more evaluation metrics (precision, recall, F1)
6. **Visualization**: Charts for training curves, convergence plots
7. **Differential Privacy**: Add noise for privacy guarantees
8. **Client Selection**: Random sampling of clients per round
9. **Asynchronous FL**: Handle slow/disconnected clients
10. **Model Compression**: Reduce communication overhead

## Summary

This federated learning simulation demonstrates the complete FL workflow with:
- ✅ Distributed training on local datasets
- ✅ FedAvg aggregation algorithm
- ✅ Global model testing and distribution
- ✅ Real-time monitoring and logging
- ✅ User control at every step
- ✅ Realistic simulation of training dynamics

Perfect for learning, teaching, and prototyping federated learning systems!
