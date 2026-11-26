from f1_telemetry_platform.ingestion.rate_limit import RateLimiter
import time
class FakeClock:
    def __init__(self):
        self.now = 0.0
    def __call__(self):
        return self.now

def test_rate_limit_1_second():
    clock = FakeClock()
    sleeps = []

    def fake_sleep(seconds):
        sleeps.append(seconds)
        clock.now += seconds

    limiter = RateLimiter(1, 100, clock=clock, sleep=fake_sleep)

    limiter.acquire()
    assert sleeps == []
    limiter.acquire()
    assert sleeps == [1.0]

def test_rate_limit_1_minute():
    clock = FakeClock()
    sleeps = []
    
    def fake_sleep(seconds):
        sleeps.append(seconds)
        clock.now += seconds
    
    limiter = RateLimiter(10, 2, clock=clock, sleep=fake_sleep)

    limiter.acquire()
    assert sleeps == []
    limiter.acquire()
    assert sleeps == []
    limiter.acquire()
    assert sleeps == [60.0]

def test_rate_limit_window_expires():
    clock = FakeClock()
    sleeps = []
    
    def fake_sleep(seconds):
        sleeps.append(seconds)
        clock.now += seconds
    
    limiter = RateLimiter(1, 100, clock=clock, sleep=fake_sleep)

    limiter.acquire()
    assert sleeps == []

    clock.now += 2.0

    limiter.acquire()
    assert sleeps == []
