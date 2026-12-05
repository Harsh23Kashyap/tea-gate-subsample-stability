# tests

`test_teagate.py` holds 12 unit tests of `src/teagate.py`, among them a pass case on normal groups, a fail case on skewed groups and the rule that the smallest check decides.

Run from the package folder: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/`. The run before the seal printed `12 passed in 6.14s` (`results/pytest-preseal.log`).
