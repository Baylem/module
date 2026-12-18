# Gameplane Module Specification: Enshrouded

## 1. Purpose & Scope

- **Game**: Enshrouded
- **Module Slug**: `enshrouded`
- **Role**: Dedicated server module package for Gameplane.
- **Description**: Dedicated server for Enshrouded, a co-op survival and building game for up to 16 players.

---

## 2. Container Image & Architecture

- **Base Image**: `mornedhels/enshrouded-server` (community image). Pinned by digest in `template.yaml`; one entry per game version plus a floating `latest` channel.
- **Runtime Model**: the image installs and updates the server with SteamCMD into the data volume at boot.
- **User & Execution Context**: the image's own user; the template sets no `spec.security` override.

---

## 3. Network Ports & Protocols

| Port Name | Container Port | Protocol | Usage / Purpose |
|---|---|---|---|
| `game` | 15636 | UDP | Client gameplay traffic |
| `query` | 15637 | UDP | Steam server-browser query (not advertised) |

---

## 4. Storage & Persistence Layout

- **Mount Path**: `/opt/enshrouded`
- **Default Sizing**: `25Gi`
- **Persisted Content**: server install, world saves and `enshrouded_server.json`.
- **Saves**: the server saves every 10 minutes and on a clean shutdown.

---

## 5. Administration & Remote Console

- **Protocol**: `none`; **Console Mode**: `none`.
- Enshrouded has no RCON or stdin console, so the template declares no actions and no stop sequence. The Console tab shows container output only.

---

## 6. Configuration

| Field | Type | Default | Purpose |
|---|---|---|---|
| `SERVER_NAME` | string | `Gameplane Enshrouded Server` | Name in the server browser |
| `SERVER_SLOT_COUNT` | int | `16` | Player slots (1-16) |

Server roles (`SERVER_ROLE_*`) are set through the image's environment variables, not the dashboard.

---

## 7. Lifecycle & Graceful Shutdown

- No stop command: there is no console to send one over. The server saves on a clean shutdown; allow at least 90 seconds of termination grace so the save completes.

---

## 8. References & Upstream Documentation

- Upstream Container Repository: https://github.com/mornedhels/enshrouded-server
- Steam Dedicated Server AppID: 2278520
