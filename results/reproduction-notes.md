# Reproduction notes

The public upload is a reference implementation. It does not include the internal result ledger, raw Jetson traces, generated JSON files, generated CSV files, or benchmark archives.

To reproduce the summary values, run the implementation in `VeriNAIS` with the required NAS-Bench files and a measured target-device profile. Generated outputs should be written under local ignored output folders.

Minimum code-level check

```bash
cd VeriNAIS
python examples/smoke_reference.py
```

Full reproduction requires access to the benchmark tables and the target hardware profile used for the manuscript experiments.
