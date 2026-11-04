from abc import ABC, abstractmethod
from urllib.parse import urlsplit
from car_crawler.utils.url import normalize_url


class BaseSpider(ABC):
    name = ""
    start_urls = ()
    allowed_hosts = ()

    def __init__(self, start_urls=None):
        if start_urls:
            urls = [normalize_url(url) for url in start_urls]
            if not all(urls):
                raise ValueError("Invalid start URL")
            self.start_urls = tuple(urls)
        if not self.start_urls:
            raise ValueError("At least one start URL is required")
        for url in self.start_urls:
            if not self.allowed(url):
                raise ValueError(f"Start URL outside spider scope: {url}")

    def allowed(self, url):
        return bool(normalize_url(url)) and urlsplit(url).netloc in self.allowed_hosts

    def retry_response(self, response):
        """Return RetryHint for a known temporary notice, otherwise None."""
        return None

    @abstractmethod
    def parse(self, response):
        """Return ParseResult(items, urls); never perform HTTP or file writes."""
