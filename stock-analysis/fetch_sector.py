"""Fetch full Zerodha sector pages (no truncation) and print TSV: sector, exchange, ticker, name, mcap_cr, pe.

Usage: python3 -I fetch_sector.py software-services fmcg ...
"""
import html as htmllib
import re
import sys
import urllib.request

ROW = re.compile(
    r'href="/markets/stocks/(NSE|BSE)/([^/"]+)/".*?<div class="left">\s*<div>\s*(.*?)\s*</div>'
    r'.*?class="market_cap">\s*([\d,.-]*)\s*</div>\s*<div class="pe">\s*([\d,.-]*)\s*</div>',
    re.S,
)


def parse(html):
    return [
        (ex, tk, htmllib.unescape(re.sub(r"\s+", " ", name)), mcap.replace(",", "") or "--", pe.replace(",", "") or "--")
        for ex, tk, name, mcap, pe in ROW.findall(html)
    ]


def fetch(slug):
    req = urllib.request.Request(f"https://zerodha.com/markets/sector/{slug}/", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


if __name__ == "__main__":
    print("sector\texchange\tticker\tname\tmcap_cr\tpe")
    for slug in sys.argv[1:]:
        html = fetch(slug)
        rows = parse(html)
        links = len(set(re.findall(r'href="/markets/stocks/(?:NSE|BSE)/[^/"]+/"', html)))
        if len(rows) != links:  # layout changed: some rows didn't parse
            print(f"WARN {slug}: parsed {len(rows)} of {links} stock links", file=sys.stderr)
        for r in rows:
            print(slug, *r, sep="\t")
