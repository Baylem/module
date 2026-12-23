# Minecraft: Bedrock Edition

Minecraft: Bedrock Edition dedicated server backed by
[itzg/minecraft-bedrock-server](https://github.com/itzg/docker-minecraft-bedrock-server).

Players on consoles, phones, tablets and Windows can join. Java Edition players
cannot; use the `minecraft-java` module for them.

## Install

```sh
kubectl apply -f modules/minecraft-bedrock/template.yaml
```

## Before you install: how players connect

Current Bedrock servers no longer use the old RakNet protocol. A client first
asks TCP 19132 how to join, the server answers with a UDP address, and play
then runs over UDP. So two things must be right:

1. Both the TCP and the UDP port are open to players.
2. **Public UDP address** (`SERVER_UDP_PORTS`) is what players can reach.

| How the server is exposed | Public UDP address |
|---|---|
| Players reach port 19132 on the server's own address | `19132` (the default) |
| NodePort 31132 on a node with address 203.0.113.10 | `203.0.113.10:31132:19132` |
| Router forwards UDP 19132 to the server | `<your public IP>:19132:19132` |

If players see the server but time out while joining, this setting is the
first thing to check. A hostname does not work here, only an IP address.

## Console and players

There is no RCON. The Console tab types straight into the server, and the
actions do the same, so their answers appear in the Console tab.

**Allow list only** is off by default. When you turn it on, add players with
the **Add to allow list** action first: an empty list refuses everyone.

## Internet access

With **Require Xbox sign-in** on, the server must reach Microsoft's Minecraft
services. If it cannot within a minute, it logs `Could not connect to
Minecraft services` and stops.

## Versions

Each start fetches the newest server from Mojang, because players' games
update themselves and an older server refuses them.

## Ports

| Name | Port | Protocol | Advertised | Purpose |
|---|---|---|---|---|
| `game` | 19132 | TCP | yes | Join handshake over HTTP |
| `game-udp` | 19132 | UDP | yes | Gameplay, shared by all clients |

## Stopping

On SIGTERM the image types `stop` on the console, the server saves the world and exits. In testing this took under a second on a new world.

## Sample

See [`samples/gameserver.yaml`](samples/gameserver.yaml) for a NodePort
deployment.
