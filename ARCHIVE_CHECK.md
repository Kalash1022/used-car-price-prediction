# Archive verification — 2026-11-04

Source: `D:\ML`. Archive keeps the crawler package, tests, fixtures, source
inspection tool, dependency declarations and documentation. Generated caches,
the virtual environment and collected data are excluded from Git.

Executed from this archive copy with the already installed Python 3.11 environment:

```text
python -m unittest discover -s tests -v
Ran 26 tests — OK
python -m pip check
No broken requirements found.
python -m car_crawler --help
Exit code 0; crawl/runs/export subcommands available.
```

Tests use synthetic fixtures and a localhost HTTP server. No live crawling was
performed for the archive. Source site availability can change; this check does
not assert current production parsing coverage. README setup no longer depends
on the original Windows username or D-drive path.
