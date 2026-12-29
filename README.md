# Alchemarch engineering notes

I work on a private agent runtime. If an agent produces a change and a test passes, how can a reviewer tell whether the test covered the change they are about to accept?

My first case study follows that question through a small example you can run in under a minute. Try changing the candidate after verification. The passing result becomes stale even if the new candidate looks plausible.

[Engineering record](RECORD.md) · [What the checks establish](PROOF.md)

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
