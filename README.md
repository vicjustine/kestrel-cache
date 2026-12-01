# kestrel

Berth allocation rules engine. Decides whether a vessel can take a berth
for a requested window, and refuses with a reason when it cannot.

## Layout

| Path | What it is |
|---|---|
| `src/kestrel/rules.py` | the engine: `fits`, `overlaps`, `allocate`, `utilisation` |
| `schema/request.json` | the request contract, draft 2020-12 |
| `tests/test_rules.py` | the engine's behaviour, 10 tests |
| `tests/test_schema.py` | the contract, 5 tests |

## Dependencies

Three files describe the environment, and all three change what the
suite runs against:

- `pyproject.toml` — the package and its direct dependency range
- `requirements.txt` — the test tool versions
- `constraints.txt` — pinned transitive versions

## Running the suite

```
pip install -r requirements.txt -c constraints.txt
pip install -e .
pytest -q
```

Expected: `15 passed`.

## Measurements

Lengths and draughts are whole centimetres. Windows are half-open, so a
berth freed at 14:00 can be taken at 14:00.
