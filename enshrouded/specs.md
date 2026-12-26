# Gameplane Module Specification: Enshrouded

## 1. Purpose & Scope

- **Game**: Enshrouded
- **Module Slug**: `enshrouded`
- **Role**: Dedicated server module package for Gameplane.
- **Description**: Dedicated server for Enshrouded, a co-op survival and building game for up to 16 players.

---

## 2. Container Image & Architecture

- **Base Image**: `mornedhels/enshrouded-server`. Pinned by digest in `template.yaml`; one entry per game version plus a floating `latest` channel.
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
- **Persisted Content**: everything the server writes under the mount, world saves included; a backup of the whole mount restores cleanly onto a fresh pod.
- **Saves**: the server saves every 10 minutes and on a clean shutdown.

---

## 5. Administration & Remote Console

- **Protocol**: `none`; **Console Mode**: `none`.
- Enshrouded has no RCON or stdin console, so the template declares no actions and no stop sequence. There is no Console tab; container output is in the Logs tab.

---

## 6. Configuration

| Field | Type | Default | Purpose |
|---|---|---|---|
| `SERVER_NAME` | string | `Gameplane Enshrouded Server` | Name in the server browser |
| `SERVER_SLOT_COUNT` | int | `16` | Player slots (1-16) |

Server roles (`SERVER_ROLE_*`) are set through the image's environment variables, not the dashboard.

---

## 7. Lifecycle & Graceful Shutdown

- No stop command: there is no console to send one over. The server saves on a clean shutdown; `spec.terminationGracePeriodSeconds: 90` gives that save time to complete (Gameplane 0.6.4 or newer; older versions ignore the field and use 30 seconds).
