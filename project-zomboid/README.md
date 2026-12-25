# `project-zomboid` module

Gameplane GameTemplate for Project Zomboid dedicated servers.

## Install

```sh
kubectl apply -f modules/project-zomboid/template.yaml
```

## Image

[`sknnr/zomboid-dedicated-server`](https://github.com/jsknnr/project-zomboid-server).

## Console & RCON

Project Zomboid's RCON is genuine Source-RCON-protocol — every actively
maintained RCON client library that supports PZ implements the plain
Source wire protocol with no special-casing. The **Console** tab, player
moderation (kick/ban), and the **Save world** action all ride this
connection (no `consoleMode` is set, so it defaults to `rcon`).

The image's startup script makes the server listen on the pod IP only, where
the agent cannot reach RCON. The template removes that option from the script
before running it, so the server listens on every address of the pod.

## Mods

Workshop mods are entirely config-driven: the game's own SteamCMD sync
downloads whatever is listed in **Workshop item IDs**, and **Mod IDs**
(the corresponding internal `mod.info` IDs, same order) activates them.
Both fields are required together — a Workshop item with no matching Mod
ID downloads but never loads. There is no panel-managed mods folder for
this game (no `capabilities.mods` block): Workshop content is entirely
game-managed via these two config fields, not files an admin drops in.

## Ports

| Name   | Port  | Protocol | Advertised |
| ------ | ----- | -------- | ---------- |
| game   | 16261 | UDP      | yes        |
| direct | 16262 | UDP      | yes        |
| rcon   | 27015 | TCP      | no         |

RCON is a separate port from the game port (unlike CS2/GMod), running on
PZ's canonical default, **27015**.

## Storage

The PVC mounts at `/home/steam/Zomboid`. `ZOMBOID_DATA_PATH` points the image
there, so the volume holds the worlds (`Saves/`), the settings (`Server/`) and
the player accounts (`db/`). Default size is 15 GiB.

The game itself is not on the volume. SteamCMD downloads it (about 7 GB) each
time the pod is replaced, and the startup probe allows one hour for that.

## Upgrading from 1.x

**In 1.x the world is not on the volume.** It is only inside the running
container, in `/home/steam/zomboid_data`. A restart, a stop or this update
deletes it, and backups made with 1.x do not contain it. Copy it to the volume
first. Version 2.x then finds it there.

Do this **before** the module is updated. A Module without `spec.version`
updates by itself when a new version is published. If yours has none, set it to
the 1.x version you run now, then update when the copy is done.

Do not stop or restart the server before the copy. Set the namespace and the
server name first:

```sh
NS=gameplane-games
SERVER=my-server
```

1. Ask players to leave, then save the world. The answer must be `World saved`.

   ```sh
   kubectl exec -n "$NS" "$SERVER-0" -c game -- bash -c 'rcon --address "$(hostname -i):27015" --password "$RCON_PASSWORD" save'
   ```

2. Copy everything to the volume.

   ```sh
   kubectl exec -n "$NS" "$SERVER-0" -c game -- cp -a /home/steam/zomboid_data/. /home/steam/Zomboid/
   ```

3. Compare both folders. Only `server-console.txt` and files in `Logs/` may
   differ. If anything else does, repeat steps 1 and 2.

   ```sh
   kubectl exec -n "$NS" "$SERVER-0" -c game -- diff -rq /home/steam/zomboid_data /home/steam/Zomboid
   ```

4. Update the module to 2.x and keep the same **Server name**: the world folder
   is named after it. Join and check the world before you let players back in,
   then make a new backup.

Anything played between the copy and the update is lost, so update right after
the copy. If the pod was already replaced, the world it held cannot be recovered.

## Backups

`AUTOSAVE_INTERVAL` controls periodic saves. **Save world** forces an
immediate save. Project Zomboid can write map chunks and player data during
a live backup. For a stopped copy, shut down the server, wait for it to stop,
then request a backup with quiesce enabled. Keep the server stopped until the
backup completes. Use the Gameplane Backup CRD to request the copy. The
image also supports `BACKUPS_PERIOD` and `BACKUPS_COUNT` outside this template.

## Sample

See [`samples/gameserver.yaml`](samples/gameserver.yaml) for an example deployment manifest.
