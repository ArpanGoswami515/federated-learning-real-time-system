# Federated Learning Workflow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        FEDERATED LEARNING SYSTEM                             │
│                      Complete Workflow Visualization                         │
└─────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────┐                              ┌──────────────────────┐
│   Local Server-1     │                              │   Local Server-2     │
│   Port: 5001         │                              │   Port: 5002         │
│                      │                              │                      │
│ 📊 Train Data: 1523  │                              │ 📊 Train Data: 897   │
│ 🧪 Test Data: 312    │                              │ 🧪 Test Data: 189    │
│ 🤖 Model: v0 → v1    │                              │ 🤖 Model: v0 → v1    │
└──────────┬───────────┘                              └──────────┬───────────┘
           │                                                     │
           │ ① Connect                                  ① Connect│
           │ ② Train (10 epochs)              ② Train (10 epochs)│
           │ ③ Send Model                          ③ Send Model │
           │ ⑥ Receive Global                  ⑥ Receive Global │
           │                                                     │
           │         WebSocket Connection (Socket.IO)           │
           │                                                     │
           └─────────────────────┬───────────────────────────────┘
                                 │
                                 ▼
                    ┌────────────────────────────┐
                    │     Main Server (Global)    │
                    │        Port: 5000           │
                    │                             │
                    │  🧪 Test Data: 542 samples  │
                    │  🌐 Global Model: v0 → v1   │
                    │  📊 Accuracy: -- → 87.34%   │
                    │                             │
                    │  ① Register Servers (3/3)   │
                    │  ③ Receive Models (3/3)     │
                    │  ④ FedAvg Aggregation       │
                    │  ⑤ Test Global Model        │
                    │  ⑥ Distribute to All        │
                    └────────────────────────────┘
                                 │
                                 │
           ┌─────────────────────┴───────────────────────────────┐
           │                                                     │
           │ ① Connect                                  ① Connect│
           │ ② Train (10 epochs)              ② Train (10 epochs)│
           │ ③ Send Model                          ③ Send Model │
           │ ⑥ Receive Global                  ⑥ Receive Global │
           │                                                     │
┌──────────┴───────────┐                              ┌──────────┴───────────┐
│   Local Server-3     │                              │   (Future Servers)   │
│   Port: 5003         │                              │   Scalable Design    │
│                      │                              │                      │
│ 📊 Train Data: 1654  │                              │ 🔌 Easy to add more  │
│ 🧪 Test Data: 421    │                              │ 📈 Horizontally      │
│ 🤖 Model: v0 → v1    │                              │    scalable          │
└──────────────────────┘                              └──────────────────────┘


═══════════════════════════════════════════════════════════════════════════════
                           DETAILED PHASE BREAKDOWN
═══════════════════════════════════════════════════════════════════════════════

┌─────────────────────────────────────────────────────────────────────────────┐
│ PHASE 1: INITIAL CONNECTION & REGISTRATION                                  │
└─────────────────────────────────────────────────────────────────────────────┘

Local Server-1                Main Server                 Local Server-2/3
     │                              │                              │
     │──── WebSocket Connect ──────▶│                              │
     │                              │                              │
     │◀─── Assign Name (Server-1)──│                              │
     │                              │                              │
     │                              │◀──── WebSocket Connect ──────│
     │                              │                              │
     │                              │──── Assign Names ───────────▶│
     │                              │     (Server-2, Server-3)      │
     │                              │                              │
     │◀─── Broadcast: "3 servers connected" ────────────────────▶│
     │                              │                              │
     [READY]                    [READY]                        [READY]


┌─────────────────────────────────────────────────────────────────────────────┐
│ PHASE 2: LOCAL TRAINING (Parallel on Each Server)                           │
└─────────────────────────────────────────────────────────────────────────────┘

Server-1 (1523 samples)    Server-2 (897 samples)    Server-3 (1654 samples)
     │                            │                            │
     │ User clicks "Train"        │ User clicks "Train"        │ User clicks "Train"
     ▼                            ▼                            ▼
┌─────────────┐            ┌─────────────┐            ┌─────────────┐
│   Epoch 1   │            │   Epoch 1   │            │   Epoch 1   │
│ Loss: 1.92  │            │ Loss: 1.95  │            │ Loss: 1.88  │
│ Acc:  52%   │            │ Acc:  51%   │            │ Acc:  53%   │
└─────────────┘            └─────────────┘            └─────────────┘
     │                            │                            │
     ⋮                            ⋮                            ⋮
     ▼                            ▼                            ▼
┌─────────────┐            ┌─────────────┐            ┌─────────────┐
│  Epoch 10   │            │  Epoch 10   │            │  Epoch 10   │
│ Loss: 0.04  │            │ Loss: 0.05  │            │ Loss: 0.03  │
│ Acc:  94%   │            │ Acc:  92%   │            │ Acc:  95%   │
└─────────────┘            └─────────────┘            └─────────────┘
     │                            │                            │
[MODEL READY]              [MODEL READY]              [MODEL READY]


┌─────────────────────────────────────────────────────────────────────────────┐
│ PHASE 3: MODEL SUBMISSION TO GLOBAL SERVER                                  │
└─────────────────────────────────────────────────────────────────────────────┘

Server-1                      Main Server                    Server-2/3
     │                              │                              │
     │── Send Model (100 weights)──▶│                              │
     │   Samples: 1523              │                              │
     │   Accuracy: 0.9456           │                              │
     │                              │                              │
     │                              │◀── Send Models ──────────────│
     │                              │    (Same structure)           │
     │                              │                              │
     │                              ▼                              │
     │                    ┌──────────────────┐                     │
     │                    │ Received Models  │                     │
     │                    │   Server-1 ✓     │                     │
     │                    │   Server-2 ✓     │                     │
     │                    │   Server-3 ✓     │                     │
     │                    └──────────────────┘                     │
     │                              │                              │
     │◀─── Broadcast: "All models received" ────────────────────▶│


┌─────────────────────────────────────────────────────────────────────────────┐
│ PHASE 4: FedAvg AGGREGATION (Main Server)                                   │
└─────────────────────────────────────────────────────────────────────────────┘

                           Main Server
                                │
                    User clicks "Aggregate"
                                ▼
                    ┌────────────────────────┐
                    │   Calculate Weights:   │
                    │                        │
                    │ Total = 4074 samples   │
                    │                        │
                    │ w₁ = 1523/4074 = 37.4% │
                    │ w₂ = 897/4074  = 22.0% │
                    │ w₃ = 1654/4074 = 40.6% │
                    └────────────────────────┘
                                │
                                ▼
                    ┌────────────────────────┐
                    │ FedAvg Formula:        │
                    │                        │
                    │ For each weight i:     │
                    │ global[i] =            │
                    │   0.374×model₁[i] +    │
                    │   0.220×model₂[i] +    │
                    │   0.406×model₃[i]      │
                    └────────────────────────┘
                                │
                                ▼
                    ┌────────────────────────┐
                    │   Global Model v1      │
                    │   (100 weights)        │
                    │   Status: Aggregated   │
                    └────────────────────────┘


┌─────────────────────────────────────────────────────────────────────────────┐
│ PHASE 5: GLOBAL MODEL TESTING                                               │
└─────────────────────────────────────────────────────────────────────────────┘

                           Main Server
                                │
                   User clicks "Test Global"
                                ▼
                    ┌────────────────────────┐
                    │  Test Dataset (542)    │
                    │  Apply Global Model v1 │
                    └────────────────────────┘
                                │
                                ▼
                    ┌────────────────────────┐
                    │   Test Results:        │
                    │   Loss: 0.4521         │
                    │   Accuracy: 87.34%     │
                    │                        │
                    │   (Better than avg     │
                    │    local: 93.67%)      │
                    └────────────────────────┘


┌─────────────────────────────────────────────────────────────────────────────┐
│ PHASE 6: GLOBAL MODEL DISTRIBUTION                                          │
└─────────────────────────────────────────────────────────────────────────────┘

Server-1                      Main Server                    Server-2/3
     │                              │                              │
     │                  User clicks "Distribute"                   │
     │                              │                              │
     │◀─── Send Global Model v1 ────┤                              │
     │     (100 weights)            │                              │
     │                              │──── Send Global Model v1 ───▶│
     │                              │                              │
     ▼                              │                              ▼
┌──────────┐                        │                        ┌──────────┐
│ Apply v1 │                        │                        │ Apply v1 │
│ Status:  │                        │                        │ Status:  │
│ Updated  │                        │                        │ Updated  │
└──────────┘                        │                        └──────────┘
     │                              │                              │
     │──── Confirm Reception ──────▶│◀──── Confirm Reception ──────│
     │                              │                              │


┌─────────────────────────────────────────────────────────────────────────────┐
│ READY FOR NEXT ROUND (Optional - Can Repeat Phases 2-6)                     │
└─────────────────────────────────────────────────────────────────────────────┘

Each server now has:                Main server has:
  ✓ Global Model v1                   ✓ Global Model v1
  ✓ Local train data                  ✓ Test dataset
  ✓ Local test data                   ✓ All server connections
  ✓ Can retrain from v1               ✓ Ready for round 2
  ✓ Can test v1 locally               ✓ Can coordinate next round


═══════════════════════════════════════════════════════════════════════════════
                              DATA FLOW SUMMARY
═══════════════════════════════════════════════════════════════════════════════

┌─────────────────┐
│  Local Server   │    Training Data (Private)
│                 │    ↓
│  Train Locally  │    Model Weights (Shared)
│                 │    ↓
└────────┬────────┘    Send to Global
         │
         └────────────────────┐
                              ▼
                    ┌──────────────────┐
                    │  Global Server   │
                    │                  │
                    │  FedAvg:         │
                    │  Weighted Avg    │
                    │                  │
                    │  Global Model    │
                    └────────┬─────────┘
                             │
         ┌───────────────────┴────────────────────┐
         │                                        │
         ▼                                        ▼
┌─────────────────┐                      ┌─────────────────┐
│  Local Server   │                      │  Local Server   │
│                 │                      │                 │
│  Receive Global │                      │  Receive Global │
│  Test/Retrain   │                      │  Test/Retrain   │
└─────────────────┘                      └─────────────────┘

KEY INSIGHT: Raw data never leaves local servers!
            Only model weights are shared.


═══════════════════════════════════════════════════════════════════════════════
                           USER INTERACTION POINTS
═══════════════════════════════════════════════════════════════════════════════

LOCAL SERVER DASHBOARD (http://localhost:5001/2/3)
┌────────────────────────────────────────────────────────────┐
│  🖥️ Local Server Dashboard - Server-X                      │
├────────────────────────────────────────────────────────────┤
│  Status: [🟢 Connected]  Dataset: Train(1523) Test(312)   │
│                                                            │
│  ┌──────────────────────────────────────────────────────┐ │
│  │  Training Controls                                   │ │
│  │  Epochs: [10]  Learning Rate: [0.01]                │ │
│  │  [🏋️ Train Model] [🧪 Test Model] [📤 Send Model]  │ │
│  └──────────────────────────────────────────────────────┘ │
│                                                            │
│  Metrics: Epoch 7/10  Loss: 0.45  Acc: 85%               │
│  [████████████████░░░░] 70%                               │
│                                                            │
│  Logs:                                                     │
│  [14:23:45] 📊 Epoch 7/10: Loss=0.4521, Acc=0.8534       │
│  [14:23:43] 📊 Epoch 6/10: Loss=0.6234, Acc=0.7856       │
└────────────────────────────────────────────────────────────┘


MAIN SERVER DASHBOARD (http://localhost:5000)
┌────────────────────────────────────────────────────────────┐
│  🌐 Federated Learning Main Server                         │
├────────────────────────────────────────────────────────────┤
│  Servers: [3]  Models: [3/3]  Version: [v1]  Acc: [87%]   │
│                                                            │
│  ┌──────────────────────────────────────────────────────┐ │
│  │  1. Train Local Models                               │ │
│  │     Epochs: [10]  LR: [0.01]                         │ │
│  │     [🚀 Start Training on All Servers]               │ │
│  └──────────────────────────────────────────────────────┘ │
│                                                            │
│  ┌──────────────────────────────────────────────────────┐ │
│  │  2. Aggregate Models (FedAvg)                        │ │
│  │     [🔄 Aggregate Models] ✓ Ready                    │ │
│  └──────────────────────────────────────────────────────┘ │
│                                                            │
│  ┌──────────────────────────────────────────────────────┐ │
│  │  3. Test & Distribute                                │ │
│  │     [🧪 Test Global] [📤 Distribute Global Model]    │ │
│  └──────────────────────────────────────────────────────┘ │
│                                                            │
│  Connected Servers:                                        │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                 │
│  │Server-1  │ │Server-2  │ │Server-3  │                 │
│  │Train:1523│ │Train:897 │ │Train:1654│                 │
│  │Status:✓  │ │Status:✓  │ │Status:✓  │                 │
│  └──────────┘ └──────────┘ └──────────┘                 │
│                                                            │
│  Activity Log:                                             │
│  [14:25:30] ✅ Aggregation complete! v1, Acc: 87.34%     │
│  [14:25:15] 📥 Received model from Server-3               │
└────────────────────────────────────────────────────────────┘


═══════════════════════════════════════════════════════════════════════════════
