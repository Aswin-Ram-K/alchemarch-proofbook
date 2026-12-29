# Alchemarch engineering notes

I work on a private agent runtime. If an agent produces a change and a test passes, how can a reviewer tell whether the test covered the change they are about to accept?

These short Python examples isolate two ways an agent workflow can fail. Each uses fictional data and runs offline with Python 3.10 or later.

| Example | What you can verify | Tests |
|---|---|---|
| [01 · Revision review](examples/01-revision-review/) | Change the request or inventory after a check and the earlier result becomes unusable. | 7 |
| [02 · Replay-safe intake](examples/02-replay-safe-intake/) | Interrupt a delivery after the inventory update. Replay it and check that the count stays at eight. | 6 |

Run both suites from the repository root.

```sh
python3 -B -m unittest -v
python3 -B -m unittest discover -s examples/02-replay-safe-intake -v
```

The examples demonstrate the stated behavior locally. They do not certify a private deployment.

[Engineering record](RECORD.md) · [What the checks establish](PROOF.md)

[![Watch a 24-second walkthrough of the public example](media/review.png)](https://github.com/Aswin-Ram-K/alchemarch-proofbook/blob/main/media/review.mp4)

[Watch the walkthrough](https://github.com/Aswin-Ram-K/alchemarch-proofbook/blob/main/media/review.mp4) · [Read the test cases](test_demo.py) · [More engineering work](https://github.com/Aswin-Ram-K)

The walkthrough visualizes output from this public example. It uses fictional records and contains no footage of the private system.

## Revision-bound review

A runnable Python example of tracking a requested change from proposal through verification. It uses a fictional park inventory. The request adds two signs to Maple Loop and leaves the rest of the inventory alone.

### Run it

Use Python 3.10 or later. The example uses the standard library and runs offline.

```sh
python3 -B demo.py
python3 -B -m unittest -v
```

The proposer creates a candidate inventory. A separate function checks the candidate against the request and the starting inventory. The decision uses the check only when it covers the same request, starting revision, and candidate revision.

| Evidence presented | Decision |
| --- | --- |
| Passing check for the exact request and revisions | Accept |
| Missing check | Hold |
| Check from an earlier revision | Hold |
| Check that detects an unrelated inventory change | Hold |

See [Proof notes](PROOF.md) for a walkthrough and what the tests cover.
