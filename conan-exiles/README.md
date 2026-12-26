# Conan Exiles

Conan Exiles dedicated server backed by
[ipshosting/conan](https://hub.docker.com/r/ipshosting/conan).

This is the native Linux server; no Wine is involved.

## Install

```sh
kubectl apply -f modules/conan-exiles/template.yaml
```

## Before you install

- The server uses about 9 GB of memory even when empty. The template asks for
  10 GB and allows 14 GB.
- The image's authors ask for 35 GB of disk; the template requests 40 GB.
- It runs only on amd64 nodes.
- With NodePorts, keep the `raw` port one above the `game` port, because
  clients work it out from the game port.

## Console and players

The Console tab uses Source RCON. Useful commands: `help`, `listplayers`,
`broadcast <message>`, `listbans`, `SetServerSetting <name> <value>`.

Do not type `shutdown` in the console: it quits **without saving**. Use the
Stop button instead.

To become an admin in game, enter the **Admin password** in the game's server
settings screen.

## Ports

| Name | Port | Protocol | Advertised | Purpose |
|---|---|---|---|---|
| `game` | 7777 | UDP | yes | Gameplay |
| `raw` | 7778 | UDP | yes | Gameplay, always the game port plus one |
| `query` | 27015 | UDP | yes | Steam server list |
| `rcon` | 25575 | TCP | no | Source RCON |

## Stopping

SIGTERM only. The image turns it into SIGINT, which saves the world. This took 4 minutes in testing and grows with uptime, so `terminationGracePeriodSeconds` is 330. RCON `shutdown` exits without saving, so `lifecycle.stop` is deliberately not declared.

## Sample

See [`samples/gameserver.yaml`](samples/gameserver.yaml) for a NodePort
deployment.
