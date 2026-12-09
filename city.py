"""Render the most recent 84 public calendar days as an isometric city."""
import datetime as dt
import math
import pathlib
import re
import urllib.request


def calendar(page):
    dates = dict(re.findall(r'data-date="([0-9-]+)"[^>]*id="([^"]+)"', page))
    counts = dict(re.findall(r'for="(contribution-day-component-[^"]+)"[^>]*>\s*(No|[0-9,]+) contributions? on', page))
    days = [(dt.date.fromisoformat(d), int(counts[key].replace(',', '').replace('No', '0'))) for d, key in sorted(dates.items())]
    if len(days) < 365 or (days[-1][0] - days[0][0]).days != len(days)-1:
        raise ValueError('Incomplete GitHub calendar')
    return days[-84:]


def render(days):
    end = days[-1][0]
    peak = max(n for _, n in days)
    active = sum(n > 0 for _, n in days)
    total = sum(n for _, n in days)
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 314">
<title>{total} contributions on {active} days in 12 weeks ending {end}</title>
<rect width="960" height="314" rx="18" fill="#191a21"/>
<g font-family="monospace" fill="#f5efed">
<text x="38" y="49" font-size="18" letter-spacing="2" fill="#ffb48d">CONTRIBUTION CITY</text>
<text x="36" y="125" font-size="66" font-weight="bold">{total}</text>
<text x="39" y="153" font-size="19">contributions</text>
<text x="39" y="201" font-size="17" fill="#91dfcd">{active} active days</text>
<text x="39" y="229" font-size="17" fill="#91dfcd">{peak} on the busiest day</text>
<text x="39" y="279" font-size="15" fill="#c5beca">12 weeks ending {end:%d %b %Y}</text>
</g>''']
    for i, (day, n) in sorted(enumerate(days), key=lambda item: sum(divmod(item[0], 7))):
        week, row = divmod(i, 7)
        x, y = 570 + (week-row)*31, 96 + (week+row)*11
        h = 4 + round(76*math.log1p(n)/math.log1p(peak)) if n else 4
        top, left, right = ('#ffc28f','#c86c5a','#87455b') if n and n == peak else ('#91dfcd','#38837f','#24525e') if n else ('#373747','#2b2b39','#242432')
        parts.append(f'<g transform="translate({x} {y})"><title>{day} · {n}</title><path fill="{left}" d="M-28 0l28 10v-{h}l-28-10z"/><path fill="{right}" d="M0 10l28-10v-{h}l-28 10z"/><path fill="{top}" d="M-28 -{h}l28-10 28 10-28 10z"/>')
        for floor in range(10, h-3, 10):
            parts.append(f'<path fill="#fff1c8" opacity=".78" d="M-22 -{floor-3}l5 2v3l-5-2zM-12 -{floor-7}l5 2v3l-5-2zM8 -{floor-6}l5-2v3l-5 2z"/>')
        parts.append('</g>')
    return '\n'.join(parts + ['</svg>',''])


if __name__ == '__main__':
    req = urllib.request.Request('https://github.com/users/MO7KUN/contributions', headers={'User-Agent': 'MO7KUN-profile'})
    with urllib.request.urlopen(req, timeout=30) as response:
        days = calendar(response.read().decode())
    if abs((dt.datetime.now(dt.timezone.utc).date() - days[-1][0]).days) > 1:
        raise ValueError('Stale GitHub calendar')
    pathlib.Path('assets/city.svg').write_text(render(days), encoding='utf-8')
