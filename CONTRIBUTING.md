# Contributing

DFTLint is early. Small, test-backed improvements are especially welcome.

## Development

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
```

Run both examples:

```bash
dftlint analyze examples/good_scan/design.json \
  --config examples/good_scan/config.toml

dftlint analyze examples/broken_scan/design.json \
  --config examples/broken_scan/config.toml --fail-on none
```

## Adding a Rule

1. Add the rule to `src/dftlint/rules.py`.
2. Implement the analysis in `src/dftlint/analyzer.py`.
3. Add a focused fixture or extend an example.
4. Add a regression test.
5. Document the rule in `docs/rules.md`.

Every finding should say what is wrong, where it is, why it matters, and what
the user can do next.
