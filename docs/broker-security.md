# Securing the broker

Boréale for Home Assistant trusts the broker: whoever can publish on a console's topics can
send it an order (`<prefix>/<id>/<order>/set`) or make up its `state`. The integration reads only documents whose `schema` it knows, and the console
checks what it accepts (*Orders received*, *Orders
may change the play timer*), but it cannot tell a client from another one: that is the broker's job.
This page gives a Mosquitto set-up where each client can do only what it needs.

**What the broker protects**: it decides who may read a console's state and who may send it
orders. With the settings below, only Home Assistant sends orders, and only the console writes
its state. Without them, any client that can log in can do both.

## What each client does

| Client | Reads | Writes |
|---|---|---|
| **Home Assistant** (the integration) | everything the console publishes: `state`, `system`, `games`, `availability`, `activity`, `activity/<date>`, `names`, `week`, `event`, `report`, `capabilities`, `icon/+` | the orders `<id>/<order>/set` (retained), `<id>/playshelf/<order>/set` (PlayShelf, not retained), its version on `<id>/integration` (retained, emptied when the entry is removed) |
| **The console** (PlayGuard, PlayShelf, or their agent) | the orders `<order>/set`, and `integration` | its documents (everything above), its last will on `availability`, the MQTT discovery under `homeassistant/`; it empties each order once handled (an empty retained message on `<order>/set`) |
| **A Lantern bridge** | `<id>/order/+` (the rescan button) | `<id>/state`, `availability`, `event` |

`<prefix>` is `boreale` (Boréale's tree) or `playguard` (the earlier tree, or a prefix of
your own); a console's own topics are under `<prefix>/<id>/`, those of PlayGuard under
`<prefix>/<id>/playguard/`, PlayShelf's under `<prefix>/<id>/playshelf/`. Adding a console by hand
also listens to `+/+/state`, `+/+/+/state` and `+/+/+/+/state` for a few seconds.

## Mosquitto

`mosquitto.conf`:

```
listener 8883
cafile   /etc/mosquitto/certs/ca.crt
certfile /etc/mosquitto/certs/server.crt
keyfile  /etc/mosquitto/certs/server.key
tls_version tlsv1.2

allow_anonymous false
password_file /etc/mosquitto/passwd
acl_file      /etc/mosquitto/acl
```

Create the users with `mosquitto_passwd -c /etc/mosquitto/passwd homeassistant`, then
`mosquitto_passwd /etc/mosquitto/passwd playguard` (and the bridge's, if any). Anonymous access
is refused: without a user name, a client reads and writes nothing.

`/etc/mosquitto/acl` (the console's user is `playguard`, the bridge's `lantern-bridge`; adapt the
prefixes to yours):

```
# Home Assistant: reads every console, sends orders, tells the version.
user homeassistant
topic read  boreale/#
topic read  playguard/#
topic write boreale/+/+/set
topic write boreale/+/+/+/set
topic write boreale/+/integration
topic write playguard/+/+/set
topic write playguard/+/integration
topic read  lantern-bridge/#
topic write lantern-bridge/+/order/+
# Home Assistant's own MQTT discovery (the MQTT integration), and the console's.
topic readwrite homeassistant/#

# The console (and its agent): publishes its state, reads orders.
user playguard
topic readwrite boreale/#
topic readwrite playguard/#
topic readwrite homeassistant/#

# A Lantern bridge: publishes its state, reads its orders.
user lantern-bridge
topic write lantern-bridge/+/state
topic write lantern-bridge/+/availability
topic write lantern-bridge/+/event
topic read  lantern-bridge/+/order/+
```

The development environment (`scripts/dev.sh up`, see CONTRIBUTING.md) runs a Mosquitto with exactly
these rules (`dev/mosquitto/acl`), a quick way to see them at work.

To give each console its own user, named like the console's id (`living-room`), replace the
`user playguard` block with patterns: `%u` is the user name.

```
pattern readwrite boreale/%u/#
pattern readwrite playguard/%u/#
```

Notes:

- Mosquitto's rules only add up: a topic not listed is refused. `#` never matches `$SYS`.
- If Home Assistant's MQTT is used for other things, keep the access they need (often
  `topic readwrite #` for `homeassistant`); the lines above are the minimum for Boréale.
- The console clears an order by publishing on `<order>/set`, so it needs to write there: it can
  therefore send itself an order, which is harmless. What the console must not do is lend its
  user to anything else.
- With the Mosquitto app of Home Assistant, the app's own settings (users, ACL) replace the files above; the
  rules are the same.
- With TLS, give the broker's address in the console's link (*Remote access › MQTT / Home
  Assistant*) and Home Assistant's MQTT integration; a self-signed certificate must be trusted by
  both.

## What Home Assistant refuses to read

Whoever can publish on the broker can send Home Assistant a huge or deeply
nested document. The integration ignores, without an error, any retained
document over 256 KiB (1 MiB for `games`) or nested deeper than 32 levels,
and does the same for a Lantern bridge's `state` and for the state it finds
during discovery; a bridge's `event` line is capped at 16 KiB. The last good
state stays; the log (Debug) says why one was skipped. Keep the ACL above
for the rest: a cap is a safety net, not access control.

## Check

Use a made-up topic, so that a wrong ACL cannot hurt: Home Assistant's user must not write
outside the order topics, and an anonymous client must get nothing.

```
mosquitto_sub -h <broker> -p 8883 --cafile ca.crt -u playguard -P … -t 'boreale/<id>/check' &
mosquitto_pub -h <broker> -p 8883 --cafile ca.crt -u homeassistant -P … -t 'boreale/<id>/check' -m x
mosquitto_sub -h <broker> -p 8883 --cafile ca.crt -t '#' -C 1 -W 3
```

The first subscriber must not see `x` (Mosquitto drops the message without telling the sender;
the broker's log with `log_type all` shows it). The last line, without a user name, must be
refused.

Other brokers (EMQX, HiveMQ, NanoMQ, VerneMQ) have their own rules; the table above says what
each client needs.
