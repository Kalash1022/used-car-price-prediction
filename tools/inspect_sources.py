"""Inspect a small number of public pages, with the crawler's robots policy."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bs4 import BeautifulSoup
from car_crawler.config.settings import Settings
from car_crawler.core.downloader import Downloader, DownloadError
from car_crawler.utils.logger import configure_logging


def main():
    configure_logging()
    target = Path("data/inspection")
    target.mkdir(parents=True, exist_ok=True)
    for source, host, url in (("bonbanh", "bonbanh.com", "https://bonbanh.com/oto"),
                              ("chotot", "xe.chotot.com", "https://xe.chotot.com/mua-ban-oto")):
        downloader = Downloader(Settings(retries=1, timeout=15), [host, "www." + host])
        try:
            response = downloader.get(url)
            print(source, "status", response.status, "bytes", len(response.body))
            (target / f"{source}.html").write_bytes(response.body)
            if response.status != 200:
                continue
            soup = BeautifulSoup(response.body, "html.parser")
            print("Scripts:", [(node.get("id"), node.get("type"), len(node.get_text())) for node in soup.find_all("script") if node.get("id") or node.get("type") == "application/ld+json"])
            if source == "bonbanh":
                link = soup.select_one('.car-item a[href]')
            else:
                link = soup.select_one('a[href*=".htm"]')
            if link:
                from car_crawler.utils.url import normalize_url
                detail = downloader.get(normalize_url(link["href"], response.url))
                print(source, "detail status", detail.status)
                (target / f"{source}_detail.html").write_bytes(detail.body)
        except DownloadError as exc:
            print(source, type(exc).__name__, str(exc))
        finally:
            downloader.close()


if __name__ == "__main__":
    main()
