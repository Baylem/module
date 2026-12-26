# `7-days-to-die` module

Gameplane GameTemplate for 7 Days to Die dedicated servers.

## Install

```sh
kubectl apply -f modules/7-days-to-die/template.yaml
```

## Image

[`vinanrra/7dtd-server`](https://github.com/vinanrra/Docker-7DaysToDie), a
[LinuxGSM](https://linuxgsm.com/)-based wrapper. Its Dockerfile declares
**five separate volumes**, none nested inside another:

| Path | Holds |
| --- | --- |
| `/home/sdtdserver/.local/share/7DaysToDie/` | World saves ("where maps are stored") |
| `/home/sdtdserver/serverfiles/` | Server install, `Mods/`, `serverconfig.xml` |
| `/home/sdtdserver/log/` | Server logs |
| `/home/sdtdserver/lgsm/backup/` | LinuxGSM's own backups |
| `/home/sdtdserver/lgsm/config-lgsm/sdtdserver/` | LinuxGSM wrapper config |

The entrypoint script (`user.sh`) and the LinuxGSM checkout are baked
directly under `/home/sdtdserver`, a sibling of all five, so mounting the
parent shadows the entrypoint itself and the container won't start at all.

## Storage

Two volumes persist:

| Volume | Mount path | Default size |
| --- | --- | --- |
| data | `/home/sdtdserver/.local/share/7DaysToDie` (world saves) | 10 GiB |
| `serverfiles` (`spec.storage.extra`) | `/home/sdtdserver/serverfiles` (server install, `Mods/`, `serverconfig.xml`) | 45 GiB |

The other three directories are not persisted.

The Gameplane agent mounts only the data volume. So there is no configSchema
for in-game server settings, and the Files tab cannot reach
`serverconfig.xml`. This image documents no env-var mechanism for those
settings either.

## Console & RCON — intentionally disabled

`rcon: { protocol: none }`, deliberately. 7 Days to Die's console is
telnet on port 8081 (declared in `ports[]` even though unused, matching
the image's own docs), and the CRD's `RCONSpec` supports it
(`protocol: telnet`). The blocker is the password: 7 Days to Die keeps
`TelnetPassword` in `serverconfig.xml`, which is on the `serverfiles` volume
that the Gameplane agent does not mount (see Storage above), and this Docker
wrapper documents no env var that sets it another way. None of the CRD's
three password mechanisms (`passwordSecretRef`, `passwordFile`,
operator-generated) has anywhere to deliver the value to the game. Rather
than invent an unconfirmed config, this template ships with RCON off. A
wrong config is worse than none.

No `lifecycle.stop` capability either (it requires RCON) — but this isn't
a gap: the image's own entrypoint (`user.sh`) traps `SIGINT`/`SIGTERM` and
runs LinuxGSM's own `sdtdserver stop`, which performs the game's graceful
save-and-shutdown itself. This game already saves cleanly on the pod's
normal SIGTERM.

## Mods

The generic Mods tab is not offered — `Mods/` lives on the `serverfiles`
volume, which the Gameplane agent does not mount, the same reason
`serverconfig.xml` is out of reach. 7 Days to Die mods are also folders (each
with a `ModInfo.xml`), not loose files.

Instead, this template exposes the image's own **first-install mod
installer** as config fields: **Install Undead Legacy** / **Install Darkness
Falls** (overhaul mods, mutually exclusive), **Install Alloc's Fixes**, and
**Additional mod URLs** (comma-separated direct `.zip`/`.rar` links). Mods
install before the server is considered ready.

## Ports

| Name     | Port  | Protocol | Advertised |
| -------- | ----- | -------- | ---------- |
| game     | 26900 | TCP      | yes        |
| game-udp | 26900 | UDP      | yes        |
| game2    | 26901 | UDP      | yes        |
| game3    | 26902 | UDP      | yes        |
| telnet   | 8081  | TCP      | no         |

All four game ports must be reachable by clients for server discovery and
gameplay. `telnet` is declared but not advertised/used by Gameplane (see
Console & RCON above).

## Backups

A backup captures the world-saves volume (saves + generated-world data). It
does **not** capture the `serverfiles` volume (`serverconfig.xml`, `Mods/`,
the server install).

## Known limitations

- No wizard-configurable server settings (name, max players, difficulty,
  PVP, day length, ...) — see Storage above. `serverconfig.xml` persists in
  `serverfiles/`, but the Files tab only reaches the world-saves volume, so
  edit it another way (for example `kubectl exec`).
- No RCON console, no player moderation/backup-quiesce capabilities.
- The previous draft's `consoleMode: pty` is **not** carried into this
  template — `consoleMode` is left unset, which now resolves to `"none"`
  automatically since `rcon.protocol` is `"none"`. Separately (and outside
  what this fix covers), PTY attach likely wouldn't have worked on this
  image anyway: LinuxGSM manages the game's own session, and the
  container's foreground process (per `install.sh`) ends up being a log
  `tail`, not the game's stdin. Flagged here rather than left silently
  assumed to work, since it wasn't independently verified.

## Sample

See [`samples/gameserver.yaml`](samples/gameserver.yaml) for an example deployment manifest.
