# VeriNAIS public package

This upload is organized for the public VeriNAIS repository.

Root layout

- `VeriNAIS`
- `results`
- `README.md`

`VeriNAIS` contains the reference implementation, smoke test, NAS wrappers, STL monitor, gatekeeper, hardware lookup interface, and Jetson measurement harness.

`results` contains human-readable result summaries only. It does not include raw traces, generated JSON files, generated CSV files, benchmark archives, or manuscript build files.

The implementation can regenerate local experiment outputs when the required benchmark files and device profiles are supplied by the user.
