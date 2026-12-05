# Environment setup on a fresh machine

Needs uv (0.11 or later) and network access for the first install. No Docker, no credentials.

1. Get the inputs. Clone tea-lang and check out the pinned commit into `private/third_party/tea-lang`:
   ```
   git clone https://github.com/tea-lang-org/tea-lang private/third_party/tea-lang
   git -C private/third_party/tea-lang checkout 9a2e244fa3afa77e7108b943371a067bf9f0eec4
   ```
2. Build the Python environment from the lockfile:
   ```
   cd environment
   uv python install 3.12
   uv sync --python 3.12 --frozen
   ```
3. Check it, from the package folder:
   ```
   environment/.venv/bin/python -m pytest -q tests/
   ```
   `src/teagate.py` checks the sha256 of every CSV it reads and stops on a mismatch.

The sealed extension runner also imports `prt.integrity` from the toolkit folder two levels above the package (`../../toolkit`).
