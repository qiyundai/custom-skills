import fcntl, json, os, tempfile, time
from contextlib import contextmanager
from pathlib import Path


class Store:
    def __init__(self, path):
        self.path = Path(path)

    def _read(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {}
        except ValueError:
            return None
        return data if isinstance(data, dict) else None

    @contextmanager
    def _edit(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(f"{self.path}.lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            data = self._read()
            if data is None:
                os.replace(self.path, f"{self.path}.damaged-{time.time_ns()}")
                data = {}
            yield data
            text = json.dumps(data, ensure_ascii=False, indent=2)
            fd, tmp = tempfile.mkstemp(dir=self.path.parent)
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    f.write(text); f.flush(); os.fsync(f.fileno())
                os.replace(tmp, self.path)
            except BaseException:
                os.unlink(tmp)
                raise

    def get(self, key, default=None):
        return (self._read() or {}).get(key, default)

    def set(self, key, value):
        with self._edit() as data:
            data[key] = value

    def delete(self, key):
        with self._edit() as data:
            data.pop(key, None)
