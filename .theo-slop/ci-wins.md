# CI execution time

The single test job in ci.yml covers distinct Python versions (3.11 and 3.14). PR concurrency cancels stale runs and the job timeout is 15 minutes. No duplicate builds, forced serialization, Nix, Cargo or explicit tool compilation. Both actions use release tags listed in actions.lock. Neither pipx nor Poetry has an explicit dependency cache. Cache savings are unmeasured.

## One measured opportunity

When the project environment is already selected, invoke its Python directly. For CI, set POETRY_VIRTUALENVS_IN_PROJECT=true before install and run `.venv/bin/python -m unittest discover -s tests -v` after installation. Verify interpreter selection on both matrix versions before adoption.

Cloud VM, Python 3.12.14, Poetry 2.5.3, activated project venv. Five alternating pairs of `poetry run python -m unittest discover -s tests -v` and `python -m unittest discover -s tests -v` passed 21 tests each. Wall seconds exclude installation and queue time.

| Poetry | Direct | Saved |
|---:|---:|---:|
|1.930223276|1.414539268|0.515684008|
|1.666072359|1.272781185|0.393291174|
|1.947997723|1.283123234|0.664874489|
|1.726158156|1.265575748|0.460582408|
|1.705068648|1.287300706|0.417767942|

Median paired saving is 0.461 seconds per job locally. Hosted runner savings are unknown. Documentation only. No action lock update required.
