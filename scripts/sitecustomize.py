# Loads the write-only-if-changed layer for every generator script.
try:
    import _nowrite
    _nowrite._install()
except Exception:
    pass
