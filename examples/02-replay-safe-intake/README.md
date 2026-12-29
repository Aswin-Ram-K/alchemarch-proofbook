# 02 · Recovering a seed inventory intake

An assistant records a delivery of eight snap pea seed packets for a fictional school garden. The inventory records the arrival, then the assistant is interrupted before saving the receipt. On replay, the assistant recovers the original receipt and the inventory still shows eight packets.

## Run the example

From the repository root, use Python 3.10 or later. The demo uses the `sqlite3` module in the standard library and creates its database files in a temporary directory.

```sh
python3 -B examples/02-replay-safe-intake/replay_demo.py
python3 -B -m unittest discover -s examples/02-replay-safe-intake -v
```

## How the replay works

1. The client saves the request and a stable intake ID before contacting the inventory.
2. The inventory uses that ID to look up the original receipt inside a transaction. It inserts an arrival only for an ID it has yet to record. Reusing an ID with a different payload raises an error.
3. The client stores the receipt after the inventory commits. The program injects an exception at this boundary, then reopens both databases. Replay returns the committed receipt and records it on the client.

The tests cover restart before arrival, replay after a committed arrival, repeated delivery, conflicting payloads, and two distinct deliveries with equal quantities. This example demonstrates replay behavior across two local database files and uses an injected exception to model interruption. Its evidence covers the tested scenarios on those files. Network delivery, concurrent load and machine failure are outside the demo’s scope.
