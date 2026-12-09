# -*- coding: utf-8 -*-
"""Write-only-if-changed layer for the page generators.

Every text/binary file opened for writing is buffered in memory. On close the
buffer is compared byte-for-byte with what is already on disk and the file is
only rewritten when the bytes differ. A log line per open lands in
/tmp/central/writes.log (path, WROTE or SAME).

Enabled through scripts/sitecustomize.py, which daily.sh puts on PYTHONPATH.
"""
import builtins
import io
import os
import pathlib
import sys

_real_open = builtins.open
LOG = os.environ.get('NOWRITE_LOG', '/tmp/central/writes.log')


def _log(path, action):
    try:
        with _real_open(LOG, 'a', encoding='utf8') as f:
            f.write('%s\t%s\t%s\n' % (action, os.path.basename(sys.argv[0] or ''), path))
    except Exception:
        pass


class Buf(object):
    def __init__(self, path, append=False, encoding='utf8'):
        self.path = path
        self.append = append
        self.encoding = encoding
        self.buf = []
        self.closed = False

    def write(self, s):
        if isinstance(s, str):
            if self.encoding is None:
                s = s.encode('utf8')
            else:
                s = s.encode(self.encoding)
        self.buf.append(s)
        return len(s)

    def writelines(self, lines):
        for l in lines:
            self.write(l)

    def flush(self):
        pass

    def close(self):
        if self.closed:
            return
        self.closed = True
        data = b''.join(self.buf)
        try:
            old = _real_open(self.path, 'rb').read()
        except OSError:
            old = None
        if self.append and old is not None:
            new = old + data
        else:
            new = data
        if old != new:
            d = os.path.dirname(self.path)
            if d and not os.path.isdir(d):
                os.makedirs(d, exist_ok=True)
            with _real_open(self.path, 'wb') as f:
                f.write(new)
            _log(self.path, 'WROTE')
        else:
            _log(self.path, 'SAME')

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
        return False

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass


def open(file, mode='r', *args, **kwargs):
    if isinstance(file, (str, bytes, os.PathLike)) and mode and any(c in mode for c in 'wax'):
        enc = kwargs.get('encoding')
        if 'b' in mode:
            enc = None
        elif enc is None:
            enc = 'utf8'
        return Buf(os.fspath(file), append=('a' in mode), encoding=enc)
    return _real_open(file, mode, *args, **kwargs)


def _install():
    builtins.open = open
    io.open = open

    def _write_text(self, data, encoding=None, errors=None, newline=None):
        open(str(self), 'w', encoding=encoding or 'utf8', errors=errors, newline=newline).write(data)
        return len(data)

    def _write_bytes(self, data):
        open(str(self), 'wb').write(data)
        return len(data)

    pathlib.Path.write_text = _write_text
    pathlib.Path.write_bytes = _write_bytes
