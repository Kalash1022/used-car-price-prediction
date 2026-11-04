from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Settings:
    delay: float = 1.0
    timeout: float = 15.0
    retries: int = 3
    backoff: float = 1.0
    max_pages: int = 50
    max_depth: int = 3
    max_urls: int = 10000
    max_bytes: int = 5_000_000
    export_every: int = 25
    user_agent: str = "CarCrawler/0.1"

    def __post_init__(self):
        import math
        for name in ("delay", "timeout", "backoff"):
            if not math.isfinite(getattr(self, name)):
                raise ValueError(f"{name} must be finite")
        if self.delay < 0 or self.timeout <= 0 or self.backoff < 0:
            raise ValueError("delay/backoff >= 0 and timeout > 0 required")
        if self.retries < 0 or self.max_depth < 0:
            raise ValueError("retries and max_depth must be >= 0")
        if min(self.max_pages, self.max_urls, self.max_bytes, self.export_every) < 1:
            raise ValueError("page/URL/size/export limits must be > 0")
        if not self.user_agent.strip() or any(c in self.user_agent for c in "\r\n"):
            raise ValueError("Invalid User-Agent")

    def to_dict(self):
        return asdict(self)
