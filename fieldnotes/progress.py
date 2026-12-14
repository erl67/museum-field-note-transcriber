"""Optional progress for local collection work, including slow filesystem calls."""
from threading import Event, Lock, Thread
from time import monotonic


def quiet(stage, done=None, total=None):
    """Library calls have no console output by default."""


def track(items, stage, progress):
    """Count an item only after the caller finishes processing it."""
    total = len(items)
    if total:
        progress(stage, 0, total)
    for count, item in enumerate(items, 1):
        yield item
        progress(stage, count, total)


class ConsoleProgress:
    """Print stage changes immediately and the latest count during long stages."""
    def __init__(self, write, interval=10):
        self.write = write
        self.interval = interval
        self.stopped = Event()
        self.lock = Lock()
        self.stage = self.message = ""
        self.thread = Thread(target=self._report, daemon=True)

    def __enter__(self):
        self.start = monotonic()
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.stopped.set()
        self.thread.join()

    def __call__(self, stage, done=None, total=None):
        message = stage
        if done is not None:
            message += f"  {done:,}"
            if total is not None:
                message += f"/{total:,}"
        with self.lock:
            announce = stage != self.stage or (total is not None and done == total)
            self.stage, self.message = stage, message
            if announce:
                self.write(message)

    def _report(self):
        while not self.stopped.wait(self.interval):
            with self.lock:
                if self.message:
                    self.write(f"[{monotonic() - self.start:.0f}s elapsed] {self.message}")
