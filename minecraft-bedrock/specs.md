# Gameplane Module Specification: Minecraft: Bedrock Edition

## 1. Purpose & Scope

- **Game**: Minecraft: Bedrock Edition
- **Module Slug**: `minecraft-bedrock`
- **Role**: Dedicated server module package for Gameplane.

---

## 2. Container Image & Architecture

- **Base Image**: `itzg/minecraft-bedrock-server`, a community image: no developer-published image was found. Pinned by digest in `template.yaml`.
- **Runtime Model**: Downloads Mojang's server into `/data` at start and runs it. amd64 and arm64.
- **User & Execution Context**: The image starts as root and drops to the owner of `/data` (`fsGroup: 1000`).

---

## 3. Network Ports & Protocols

| Name | Port | Protocol | Advertised | Purpose |
|---|---|---|---|---|
| `game` | 19132 | TCP | yes | Join handshake over HTTP |
| `game-udp` | 19132 | UDP | yes | Gameplay, shared by all clients |

---

## 4. Storage & Persistence Layout

- **Mount Path**: `/data`
- **Default Sizing**: `5Gi`
- **Persisted Content**: Server files, worlds, allow list, permissions and packs.

---

## 5. Administration & Remote Console

- **Console**: No RCON. `consoleMode: pty` attaches to the server's stdin; actions use `transport: stdin`.
- **Player count**: not read.
- **Actions**: Broadcast message, List players, Set time, Set weather, Set difficulty, Add to allow list, Remove from allow list, Kick player.

---

## 6. Configuration

| Field | Type | Default | Purpose |
|---|---|---|---|
| `SERVER_NAME` | string (required) | `Gameplane Bedrock` | Server name |
| `SERVER_UDP_PORTS` | string | `19132` | Public UDP address |
| `GAMEMODE` | enum | `survival` | Game mode |
| `DIFFICULTY` | enum | `easy` | Difficulty |
| `MAX_PLAYERS` | int | `10` | Max players |
| `ALLOW_LIST` | bool | `false` | Allow list only |
| `ONLINE_MODE` | bool | `true` | Require Xbox sign-in |
| `LEVEL_NAME` | string | `Bedrock level` | World |
| `LEVEL_SEED` | string | none | World seed |
| `ALLOW_CHEATS` | bool | `false` | Allow cheats |
| `VIEW_DISTANCE` | int | `32` | View distance |

---

## 7. Lifecycle & Graceful Shutdown

- On SIGTERM the image types `stop` on the console, the server saves the world and exits. In testing this took under a second on a new world.
- The readiness probe runs the image's `mc-monitor status-bedrock`.
- `EULA=TRUE` is set by the template: running a server means accepting the Minecraft EULA.

---

## 8. References & Upstream Documentation

- https://github.com/itzg/docker-minecraft-bedrock-server
