# The files in this folder are standalone eval scripts that call paid LLM APIs
# when imported. Run them one at a time with `python evals/<file>.py`.
# This stops `pytest` from collecting (and therefore running) all of them at once.
collect_ignore_glob = ["test_*.py"]
