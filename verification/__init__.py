"""Verification package; restore content-addressed historical sources when needed."""
from .import_r3_001_history import restore_history
restore_history(always_validate=False)
