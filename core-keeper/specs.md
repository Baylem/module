# Gameplane Module Specification: Core Keeper

## 1. Purpose & Scope

- **Game**: Core Keeper
- **Module Slug**: `core-keeper`
- **Role**: Dedicated server module package for Gameplane.

---

## 2. Container Image & Architecture

- **Base Image**: `escaping/core-keeper-dedicated`, a community image: no developer-published image was found. Pinned by digest in `template.yaml`.
- **Runtime Model**: Installs the Linux server with SteamCMD. amd64, and arm64 through box64.
- **User & Execution Context**: The image starts as root and drops to 1000:1000 (`fsGroup: 1000`).

---

## 3. Network Ports & Protocols

| Name | Port | Protocol | Advertised | Purpose |
|---|---|---|---|---|
| `game` | 27015 | UDP | yes | Gameplay (direct connect) |
| `query` | 27016 | UDP | no | Steam query, used for the player count |

---

## 4. Storage & Persistence Layout

- **Mount Path**: `/home/steam/core-keeper-data`
- **Default Sizing**: `5Gi`
- **Persisted Content**: Worlds, `ServerConfig.json`, `Admins.json`, bans. The install is on the extra volume `serverfiles` (`rebuildable`).

---

## 5. Administration & Remote Console

- **Console**: None: `rcon.protocol: none`, `consoleMode: none`.
- **Player count**: A2S query on port 27016.
- **Actions**: none.

---

## 6. Configuration

| Field | Type | Default | Purpose |
|---|---|---|---|
| `WORLD_NAME` | string (required) | `Gameplane Core Keeper` | World name |
| `PASSWORD` | password | none | Server password |
| `MAX_PLAYERS` | int | `10` | Max players |
| `WORLD_MODE` | enum | `Normal` | World mode |
| `WORLD_SEED` | string | none | World seed |
| `WORLD_INDEX` | int | `0` | World slot |
| `ALLOW_ONLY_PLATFORM` | string | none | Limit to one platform |

---

## 7. Lifecycle & Graceful Shutdown

- SIGTERM. The image stops the server cleanly; this took 4 seconds in testing. `terminationGracePeriodSeconds` is 60.
- `SERVER_PORT` is fixed to 27015, which turns direct connect on. The server then answers A2S queries on 27016.
- Ready once 27016 is bound.

---

## 8. References & Upstream Documentation

- https://github.com/escapingnetwork/core-keeper-dedicated
