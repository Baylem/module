# Gameplane Module Specification: V Rising

## 1. Purpose & Scope

- **Game**: V Rising
- **Module Slug**: `v-rising`
- **Role**: Dedicated server module package for Gameplane.
- **Description**: Dedicated server for V Rising, Stunlock Studios' survival game (PvP and co-op).

---

## 2. Container Image & Architecture

- **Base Image**: `trueosiris/vrising` (Ubuntu 22.04 + Wine). Pinned by digest in `template.yaml`; one entry per image release plus a floating `latest` channel.
- **Runtime Model**: the image installs the Windows server with SteamCMD into the data volume and runs it under Wine.
- **User & Execution Context**: the image's own user; the template sets no `spec.security` override.

---

## 3. Network Ports & Protocols

| Port Name | Container Port | Protocol | Usage / Purpose |
|---|---|---|---|
| `game` | 9876 | UDP | Client gameplay traffic |
| `query` | 9877 | UDP | Query port (advertised) |
| `rcon` | 25575 | TCP | Source RCON (not advertised) |

---

## 4. Storage & Persistence Layout

- **Mount Path**: `/mnt/vrising`
- **Default Sizing**: `20Gi`
- **Persisted Content**: the image's two persistent paths, `/mnt/vrising/server` (game install) and `/mnt/vrising/persistentdata` (world and settings). One PVC on their common parent covers both, so a backup holds install, saves and mods together.

---

## 5. Administration & Remote Console (RCON)

- **Protocol**: `source`, port 25575.
- **Enabling**: the image patches `ServerHostSettings.json` from `HOST_SETTINGS_<Key>__<NestedKey>` env vars; the template sets `HOST_SETTINGS_Rcon__Enabled=true` and the operator injects the password through `HOST_SETTINGS_Rcon__Password`.
- **Actions**: Broadcast (`announce`), Announce restart (`announcerestart <minutes>`), Cancel shutdown (`cancelshutdown`).

---

## 6. Configuration

| Field | Type | Default | Purpose |
|---|---|---|---|
| `SERVERNAME` | string (required) | `Gameplane V Rising Server` | Server name |
| `WORLDNAME` | string | `world1` | Save subdirectory name |

---

## 7. Lifecycle & Graceful Shutdown

- **Stop Command Sequence (`spec.capabilities.lifecycle.stop`)**:
  ```yaml
  capabilities:
    lifecycle:
      stop:
        - "shutdown 0 Server shutting down"
  ```
- The stop runs over RCON before the pod scales down, so SIGTERM never interrupts an autosave.

---

## 8. References & Upstream Documentation

- Upstream Container Repository: https://github.com/TrueOsiris/docker-vrising
