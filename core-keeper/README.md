# Core Keeper

Core Keeper dedicated server backed by
[escaping/core-keeper-dedicated](https://github.com/escapingnetwork/core-keeper-dedicated).

## Install

```sh
kubectl apply -f modules/core-keeper/template.yaml
```

## Joining

In the game choose **Join via IP** and enter the address, the port and the
password. The server log prints a line such as `203.0.113.10;27015;;password`
that fills in the whole form when pasted. Behind a NodePort, use the node
port instead of the 27015 in that line.

When **Server password** is empty, the server makes a random password at every
start and prints it in the log.

## Console and players

The server has no console and no RCON. The Players count comes from a Steam
query. To make someone an admin, edit `Admins.json` in the Files tab and
restart.

## Backups

A backup covers worlds and settings. The game install has its own volume and is
downloaded again when missing. Mods that you add by hand live in that install
volume and are **not** backed up.

## Ports

| Name | Port | Protocol | Advertised | Purpose |
|---|---|---|---|---|
| `game` | 27015 | UDP | yes | Gameplay (direct connect) |
| `query` | 27016 | UDP | no | Steam query, used for the player count |

## Stopping

SIGTERM. The image stops the server cleanly; this took 4 seconds in testing. `terminationGracePeriodSeconds` is 60.

## Sample

See [`samples/gameserver.yaml`](samples/gameserver.yaml) for a NodePort
deployment.
