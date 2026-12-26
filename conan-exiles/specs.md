# Gameplane Module Specification: Conan Exiles

## 1. Purpose & Scope

- **Game**: Conan Exiles
- **Module Slug**: `conan-exiles`
- **Role**: Dedicated server module package for Gameplane.

---

## 2. Container Image & Architecture

- **Base Image**: `ipshosting/conan`, a community image: no developer-published image was found. Pinned by digest in `template.yaml`.
- **Runtime Model**: Installs the native Linux server with SteamCMD into the data volume. amd64 only.
- **User & Execution Context**: The image starts as root and drops to 1000:1000 (`fsGroup: 1000`).

---

## 3. Network Ports & Protocols

| Name | Port | Protocol | Advertised | Purpose |
|---|---|---|---|---|
| `game` | 7777 | UDP | yes | Gameplay |
| `raw` | 7778 | UDP | yes | Gameplay, always the game port plus one |
| `query` | 27015 | UDP | yes | Steam server list |
| `rcon` | 25575 | TCP | no | Source RCON |

---

## 4. Storage & Persistence Layout

- **Mount Path**: `/home/container`
- **Default Sizing**: `40Gi`
- **Persisted Content**: Game install, world database and settings (`ConanSandbox/Saved`).

---

## 5. Administration & Remote Console

- **Console**: Source RCON on 25575; the operator injects the password through `RCON_PASSWORD`. The image accepts only letters and digits, at least 8 of them.
- **Player count**: A2S query on port 27015.
- **Actions**: Broadcast message, List players, Kick player, Ban player, List bans.

---

## 6. Configuration

| Field | Type | Default | Purpose |
|---|---|---|---|
| `NAME` | string (required) | `Gameplane Conan Exiles` | Server name |
| `PASSWORD` | password | none | Server password |
| `ADMIN_PASSWORD` | password | none | Admin password |
| `MAX_PLAYERS` | int | `40` | Max players |
| `PVP` | enum | `0` | PvP |

---

## 7. Lifecycle & Graceful Shutdown

- SIGTERM only. The image turns it into SIGINT, which saves the world. This took 4 minutes in testing and grows with uptime, so `terminationGracePeriodSeconds` is 330. RCON `shutdown` exits without saving, so `lifecycle.stop` is deliberately not declared.
- Ready once the query port is bound, which the server does last.
- `PVP` accepts only `0` or `1`, so it is an enum and not a bool.

---

## 8. References & Upstream Documentation

- https://hub.docker.com/r/ipshosting/conan
