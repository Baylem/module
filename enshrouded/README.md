# `enshrouded` module

Gameplane GameTemplate for Enshrouded dedicated servers.

## Install

```sh
kubectl apply -f modules/enshrouded/template.yaml
```

## Console

Enshrouded has no remote admin console or RCON. Server administration is limited to editing configuration files and restarting the server. There is no Console tab; container output is in the **Logs** tab.

## Ports

| Name  | Port  | Protocol | Advertised | Purpose |
| ----- | ----- | -------- | ---------- | ------- |
| game  | 15636 | UDP      | yes        | Game    |
| query | 15637 | UDP      | no         | Query   |

The query port is used for Steam server-browser listing only.

## Configuration

Player count is configured via the **Max Players** field in the New Server wizard (`SERVER_SLOT_COUNT`, range 1-16).

Enshrouded's role-based access control (Server Roles) is configured server-side via the image's environment variables (`SERVER_ROLE_*`), not through the Gameplane dashboard.

## Storage

Default PVC is 25 GiB at `/opt/enshrouded`. The server automatically saves every 10 minutes and on clean shutdown.

## Backups

A backup of the whole mount restores cleanly onto a fresh pod. The template gives the server 90 seconds to save and exit when its pod stops (`terminationGracePeriodSeconds`, Gameplane 0.6.4 or newer; older versions use 30 seconds). To allow more, set **Shutdown grace period** in the server's Lifecycle settings.

## Resources

Enshrouded is CPU- and memory-bound. Official minimum specs are quad-core 3.5GHz and 8GB RAM; full 16-slot servers benefit from 16GB+ RAM. The template defaults to 8GB request / 16GB limit with 2/4 CPU — adjust upward for heavily-modded or large-player servers.
