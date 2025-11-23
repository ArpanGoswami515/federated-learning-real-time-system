# Federated Learning System: Technical Summary (Nov 2025)

## Architecture
- **Main server**: Python Flask + Flask-SocketIO; backend in `main-server/backend`, frontend in `main-server/frontend`. Hosts WebSocket server and REST endpoints (`/api/*`).
- **Local servers**: Three independent Docker containers running identical code in `local-server/backend` with their own frontend in `local-server/frontend`. Each exposes a local HTTP+SocketIO server on its container port (mapped to host ports 5001..5003).
- **Orchestration**: `docker-compose.yml` creates a Docker network `federated-network`; `main-server` and `local-server-*` run on that network. Healthchecks used for startup ordering.

## Observed Issues (Before Fixes)
- Opening any local frontend caused all three frontends to appear connected to the main server.
- Multiple local instances displayed the same assigned name or became synchronized incorrectly on reconnects.
- Local servers attempted to auto-connect before the main server was ready, and sometimes failed due to missing `requests` lib.
- Static assets (styles/script) returned 404 initially.

## Root Causes
- **Hardcoded frontend socket target**: All frontends used `io('http://localhost:5001')` — every tab connected to the same backend (the first local server), so actions in one tab affected all tabs.
- **Absolute API URLs**: Frontends used absolute fetch URLs (e.g., `http://localhost:5001/api/status`) instead of relative paths; same origin mismatch caused cross-connections.
- **Auto-connect behavior**: Local backends attempted automatic connection at container start; if the main server wasn't fully ready, this caused retries/failures and inconsistent registration timing.
- **Registration logic**: Earlier naming logic used non-deterministic or repeating names (Alpha list) and computed name from current map length causing inconsistent assignments when re-registering or race conditions.
- **Missing dependencies & healthcheck fragility**: `requests` missing in some containers and healthcheck used Python snippet initially made the container health unreliable.
- **Browser-level session mixing**: When multiple tabs connect to backends running on different ports but frontends pointed at same backend, the browser's socket connections all went to the same server process.

## Fixes Applied
- **Frontend socket connection**: Changed to `io()` (no host) so the frontend connects to the current page's origin — ensures `http://localhost:5002` page connects to the `local-server-2` backend.
- **Relative API endpoints**: Updated fetch calls to use `'/api/...'` so each frontend hits its own backend.
- **Manual connect**: Disabled automatic auto-connect thread in `local-server/backend/app.py`; added a manual connect handler `manual_connect` that uses either provided URL or `MAIN_SERVER_URL` (`http://main-server:5000`) so connections are triggered explicitly from local frontends.
- **Deterministic server naming**: Replaced the Alpha-list naming with a global sequential counter (`Server-1`, `Server-2`, ...), and prevent duplicate registrations by checking `request.sid` membership.
- **Broadcast logs and statuses**: Main server emits `connection_log` events (connect/disconnect) and local servers emit `name_updated` and `connection_status_changed` to their frontends.
- **Healthchecks and dependencies**: Replaced fragile Python-based healthcheck with `curl` CMD-SHELL check and installed `curl` in `main-server` image; added `requests` to requirements.

## Why "One Action Affects All Three"
- The client-side WebSocket target was identical for all three frontends; the browser established socket connections all to the same backend process. The main server therefore only saw one set of registrations or the same session identifiers, producing duplicate/confusing states.

## Current Behavior (After Fixes)
- Visiting `http://localhost:5001` opens frontend that establishes socket to the container serving port 5001 and the backend at that container.
- Clicking **Connect** on each local frontend emits a `manual_connect` (backend-to-main connection happens inside that container). The main server assigns unique `Server-N` names per distinct `request.sid`.
- Main dashboard (`http://localhost:5000`) receives `server_list_update` and `connection_log` events reflecting real, per-container connections and shows logs with distinct server IDs.
- Reconnecting one local server only affects that server’s registration; counters prevent re-using IDs incorrectly.

## Naming and Registration (Stepwise)
1. Local container emits `register_local_server` when it connects to main server.
2. Main server calculates `server_counter += 1` and assigns `assigned_name = f"Server-{server_counter}"`.
3. Main server stores info under `connected_servers[request.sid]` and emits `registration_confirmed` (with `assigned_name`) back to the connecting local server.
4. Main server broadcasts `server_list_update` and `connection_log` to dashboards.

## Testing Checklist
- Start compose:
  ```bash
  docker-compose up --build
  ```
- Open three browser tabs:
  - `http://localhost:5001` (local-server-1)
  - `http://localhost:5002` (local-server-2)
  - `http://localhost:5003` (local-server-3)
- On each local page: click **Connect to Main Server** (leave URL empty to use `main-server:5000`)
- Confirm on main dashboard (`http://localhost:5000`): you should see `Server-1`, `Server-2`, `Server-3` in the list and corresponding `connection_log` entries.
- Reconnect only one server and observe only its status/name changes on the main dashboard.

## Remaining Caveats & Recommendations
- **Persistent IDs**: Current IDs are per `request.sid` (ephemeral). For durable device IDs across restarts, add a persisted client identifier (UUID) that local servers send on registration.
- **Race conditions**: Simultaneous registrations can still increment `server_counter` concurrently if scaled horizontally; use atomic counters or store state in a single process/DB if scale matters.
- **Authentication & security**: WebSocket endpoints are open; add auth tokens, TLS, and origin checks before production use.
- **Robustness**: Implement explicit deregistration on graceful shutdown and reconnection backoff with jitter.
- **Aggregation logic**: Model weight aggregation is currently simulated — replace with real aggregation (federated averaging) for production.
