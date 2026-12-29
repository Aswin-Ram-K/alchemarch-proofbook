# Proof notes

This standalone example uses fictional data. It demonstrates a reusable design choice for engineering workflows where proposing a change and evaluating the evidence are separate steps.

1. Start with a fixed inventory and a request to change a single row.
2. Produce an updated inventory and compute a revision from its contents.
3. Compare both inventories against the request. Attach the result to the original request and both exact revisions.
4. Use the result only while those inputs match. A changed request or inventory requires a fresh check.

The unit tests cover an exact passing check, missing evidence, an unrelated edit, a changed request, a changed candidate, and a changed base. They also verify that reordering inventory rows preserves the revision. Both roles run in one Python process and the check is an in-memory value. The demo’s evidence scope is limited to the checked inventory rules and decision behavior.
