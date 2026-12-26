# Rust

Rust dedicated server backed by
[didstopia/rust-server](https://github.com/Didstopia/rust-server) (SteamCMD
install, data persists under `/steamcmd/rust`).

## Install

```sh
kubectl apply -f modules/rust/template.yaml
```

## Console & Remote Management (WebRCON)

Rust's administrative interface uses **WebSocket-over-TCP** (Facepunch's `rcon.web` / WebRCON). The Gameplane agent implements this natively (`rcon.protocol: websocket`), connecting in-pod to port 28016 with password authentication supplied via `RUST_RCON_PASSWORD`.

- Console tab connects directly over WebRCON.
- Live player list with regex extraction of display names.
- Moderation (kick, ban) and server actions (broadcast, save-world, announce-restart).
- Graceful stop sequence executes `server.save` followed by `quit` over RCON before pod termination.

## Version picker (Oxide)

| Entry | Loader | Volume |
|---|---|---|
| Vanilla | `vanilla` | — no Mods tab |
| Oxide | `oxide` | `oxide/plugins` (`.cs`) |

Switching selects `RUST_OXIDE_ENABLED` for the image's built-in Oxide
support.

## Ports

| Name | Port  | Protocol | Advertised |
| ---- | ----- | -------- | ---------- |
| game | 28015 | UDP      | yes        |
| rcon | 28016 | TCP      | no (WebRCON — used by the agent in-pod) |

## Sample

See [`samples/gameserver.yaml`](samples/gameserver.yaml) for a NodePort
deployment.
