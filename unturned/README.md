# Unturned

Unturned dedicated server backed by
[ipshosting/unturned](https://hub.docker.com/r/ipshosting/unturned).

## Install

```sh
kubectl apply -f modules/unturned/template.yaml
```

## Before you install: get a login token

The server does not start without a Steam Game Server Login Token (GSLT). It is
free:

1. Open <https://steamcommunity.com/dev/managegameservers> with a Steam
   account that has a verified phone number.
2. Create a token for app ID `304930`.
3. Paste it into **Game Server Login Token**.

Use one token per server.

With NodePorts, keep the `game` port one above the `query` port, because
clients work it out from the query port.

## Console and players

There is no RCON. The Console tab types straight into the server, and the
actions do the same, so their answers appear in the Console tab. Type `help`
for the full list; Unturned separates arguments with `/`, for example
`Kick PlayerName/Reason`.

## Ports

| Name | Port | Protocol | Advertised | Purpose |
|---|---|---|---|---|
| `query` | 27015 | UDP | yes | The port players enter; answers Steam queries |
| `game` | 27016 | UDP | yes | Gameplay, always the query port plus one |

## Stopping

On SIGTERM the image types `shutdown` on the console and waits up to 30 seconds. `terminationGracePeriodSeconds` is 60.

## Sample

See [`samples/gameserver.yaml`](samples/gameserver.yaml) for a NodePort
deployment.
