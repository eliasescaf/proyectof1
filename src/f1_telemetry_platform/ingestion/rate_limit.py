import time

class RateLimiter:
    def __init__(self, max_per_second, max_per_minute, clock=time.monotonic, sleep=time.sleep):
        self.max_per_second = max_per_second
        self.max_per_minute = max_per_minute
        self._clock = clock
        self._sleep = sleep
        self._timestamps: list[float] = []

    def acquire(self)->None:
        while True:
            now = self._clock()
            self._timestamps = [t for t in self._timestamps if now - t < 60.0]
            in_last_second = sum(1 for t in self._timestamps if now - t < 1.0)
            in_last_minute = len(self._timestamps)
            
            wait = 0.0
            if in_last_second >= self.max_per_second:
                oldest_in_second = min(t for t in self._timestamps if now - t < 1.0)
                wait = max(wait, (oldest_in_second+1.0) - now)
            if in_last_minute >= self.max_per_minute:
                oldest_in_minute = self._timestamps[0]
                wait = max(wait, (oldest_in_minute + 60.0) - now)
            
            if wait <= 0.0:
                self._timestamps.append(now)
                return
            
            self._sleep(wait)
