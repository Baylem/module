# Gameplane Module Specification: Unturned

## 1. Purpose & Scope

- **Game**: Unturned
- **Module Slug**: `unturned`
- **Role**: Dedicated server module package for Gameplane.

---

## 2. Container Image & Architecture

- **Base Image**: `ipshosting/unturned`, a community image: no developer-published image was found. Pinned by digest in `template.yaml`.
- **Runtime Model**: Installs the Linux server with SteamCMD into the data volume. amd64 only.
- **User & Execution Context**: The image starts as root and drops to 1000:1000 (`fsGroup: 1000`).

---

## 3. Network Ports & Protocols

| Name | Port | Protocol | Advertised | Purpose |
|---|---|---|---|---|
| `query` | 27015 | UDP | yes | The port players enter; answers Steam queries |
| `game` | 27016 | UDP | yes | Gameplay, always the query port plus one |

---

## 4. Storage & Persistence Layout

- **Mount Path**: `/home/container`
- **Default Sizing**: `10Gi`
- **Persisted Content**: Game install, maps, workshop content and saves (`Servers/IPS`).

---

## 5. Administration & Remote Console

- **Console**: No RCON. `consoleMode: pty` attaches to the server's stdin; actions use `transport: stdin`.
- **Player count**: A2S query on port 27015.
- **Actions**: Broadcast message, Save world, List players, Set day, Set night, Kick player.

---

## 6. Configuration

| Field | Type | Default | Purpose |
|---|---|---|---|
| `GSLT` | password (required) | none | Game Server Login Token |
| `NAME` | string (required) | `Gameplane Unturned` | Server name |
| `PASSWORD` | password | none | Server password |
| `MAX_PLAYERS` | int | `24` | Max players |
| `MAP` | string | `PEI` | Map |
| `MODE` | enum | `Normal` | Difficulty |
| `PERSPECTIVE` | enum | `Both` | Camera |
| `MOTD` | string | none | Welcome message |

---

## 7. Lifecycle & Graceful Shutdown

- On SIGTERM the image types `shutdown` on the console and waits up to 30 seconds. `terminationGracePeriodSeconds` is 60.
- No readiness probe: the server only opens its ports after it has signed in to Steam with a valid token.
- The image rewrites the settings below into `Commands.dat` at each start and leaves other lines alone.

---

## 8. References & Upstream Documentation

- https://hub.docker.com/r/ipshosting/unturned
- https://docs.smartlydressedgames.com/en/stable/servers/port-forwarding.html
