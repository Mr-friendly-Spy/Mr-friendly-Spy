"""Render the last 30 days of GitHub contributions as a repository-owned SVG.

Data: https://docs.github.com/en/graphql/reference/users#contributioncalendarday
Uses only Python's standard library and the profile's existing pixel font.
The token is read from the environment and sent only to GitHub's GraphQL API.
"""

import argparse
import ast
from datetime import date, datetime, timedelta, timezone
import html
import json
import math
import os
from pathlib import Path
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
WINDOW = 30
QUERY = '''query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}'''


def fetch_calendar(login, start, now):
    token = os.environ.get('GITHUB_TOKEN')
    if not token:
        raise ValueError('GITHUB_TOKEN is required to fetch contribution data')
    payload = json.dumps({'query': QUERY, 'variables': {
        'login': login,
        'from': f'{start.isoformat()}T00:00:00Z',
        'to': now.strftime('%Y-%m-%dT%H:%M:%SZ'),
    }}).encode('utf-8')
    request = Request('https://api.github.com/graphql', data=payload, headers={
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json',
        'User-Agent': 'repository-contribution-activity',
    })
    for attempt in range(3):
        try:
            with urlopen(request, timeout=30) as response:
                return json.load(response)
        except HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise ValueError(f'GitHub API returned HTTP {error.code}') from None
        except (URLError, TimeoutError):
            if attempt == 2:
                raise ValueError('GitHub API could not be reached') from None
        time.sleep(2 ** (attempt + 1))


def normalize_calendar(response, login, start, end):
    # Fail on partial responses rather than replacing the saved graph with zeros.
    if response.get('errors'):
        raise ValueError('GitHub GraphQL returned errors; keeping the previous graph')
    try:
        weeks = response['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    except (KeyError, TypeError):
        raise ValueError('GitHub returned no contribution calendar') from None
    counts = {}
    for week in weeks:
        for item in week['contributionDays']:
            day = date.fromisoformat(item['date'])
            if not start <= day <= end:
                continue
            count = item['contributionCount']
            if type(count) is not int or count < 0 or day in counts:
                raise ValueError('Invalid or duplicate contribution day')
            counts[day] = count
    days = [start + timedelta(days=i) for i in range((end-start).days+1)]
    if len(days) != WINDOW or any(day not in counts for day in days):
        raise ValueError('Incomplete contribution calendar; keeping the previous graph')
    return {
        'username': login,
        'source': 'https://api.github.com/graphql',
        'date_basis': 'UTC calendar dates; the last day may be incomplete',
        'from': start.isoformat(),
        'to': end.isoformat(),
        'days': [{'date': day.isoformat(), 'count': counts[day]} for day in days],
    }


def render_svg(snapshot):
    font_source = (ROOT/'scripts/build-pixel-ui.cjs').read_text(encoding='utf-8')
    font = ast.literal_eval('{' + font_source.split('const font = {', 1)[1].split('\n};', 1)[0] + '}')
    navy, cyan, lime, white, muted = '#0f172a', '#22d3ee', '#a3e635', '#f4f4f0', '#a8b8ce'

    def text(label, x, y, scale=2, color=white, align='left'):
        width = (len(label)*6-1)*scale
        x -= width if align == 'right' else width/2 if align == 'center' else 0
        parts = []
        for i, char in enumerate(label.upper()):
            for row, bits in enumerate(font[char]):
                for col, bit in enumerate(bits):
                    if bit == '1':
                        parts.append(f'M{x+(i*6+col)*scale:g} {y+row*scale:g}h{scale}v{scale}h-{scale}z')
        return f'<path fill="{color}" d="{"".join(parts)}"/>'

    def rect(x, y, w, h, color, extra=''):
        return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{color}" {extra}/>'

    days = snapshot['days']
    counts = [d['count'] for d in days]
    total, active, peak = sum(counts), sum(c > 0 for c in counts), max(counts)
    start, end = date.fromisoformat(snapshot['from']), date.fromisoformat(snapshot['to'])
    period = f'{start.isoformat()} / {end.isoformat()}'
    desc = (f"{snapshot['username']}: {total} contributions over 30 days, "
            f"{active} active days, peak {peak} in one day. "
            f"{period}. UTC dates; today's count may be incomplete.")
    body = [f'<title>Contribution activity - last 30 days</title><desc>{html.escape(desc)}</desc>',
            rect(0,0,1000,380,navy), rect(0,0,1000,4,cyan),
            text('CONTRIBUTION ACTIVITY',28,24,2,white), text('LAST 30 DAYS',972,24,2,lime,'right'),
            rect(28,52,944,2,'#263750')]
    for x, number, label in [(28,total,'CONTRIBUTIONS'), (356,active,'ACTIVE DAYS'), (684,peak,'BEST DAY')]:
        body += [text(str(number),x,72,3,lime), text(label,x+100,78,2,muted)]
    # A stepped line and square points keep the chart consistent with pixel art.
    x0, x1, top, bottom = 76, 952, 140, 294
    ymax = max(4, math.ceil(peak/4)*4)
    xs = [x0+i*(x1-x0)/(WINDOW-1) for i in range(WINDOW)]
    ys = [bottom-c/ymax*(bottom-top) for c in counts]
    for i in range(5):
        value = ymax*i//4
        y = bottom-i*(bottom-top)/4
        body += [rect(x0,y,x1-x0,1,'#253750'), text(str(value),58,y-6,2,muted,'right')]
    path = f'M{xs[0]:.2f} {ys[0]:.2f}'
    for i in range(1,WINDOW):
        middle = (xs[i-1]+xs[i])/2
        path += f'H{middle:.2f}V{ys[i]:.2f}H{xs[i]:.2f}'
    body += [f'<path d="{path}V{bottom}H{x0}Z" fill="{cyan}" opacity="0.09"/>',
             f'<path d="{path}" fill="none" stroke="{cyan}" stroke-width="3"/>']
    for i,day in enumerate(days):
        label = f"{day['date']}: {day['count']} contributions"
        color = lime if day['count'] else '#52748b'
        body.append(f'<g><title>{label}</title>'+rect(xs[i]-3,ys[i]-3,6,6,color)+'</g>')
    months = ['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC']
    for i in [0,6,12,18,24,29]:
        day = date.fromisoformat(days[i]['date'])
        body.append(text(f'{day.day:02d} {months[day.month-1]}',xs[i],308,2,muted,'center'))
    body += [rect(28,338,944,1,'#263750'), text('GITHUB / DAILY UPDATE',28,354,2,cyan),
             text(period,972,354,2,muted,'right'), rect(0,376,1000,4,'#253b54')]
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="380" '
            'viewBox="0 0 1000 380" role="img" aria-label="Contribution activity over the last 30 days" '
            'shape-rendering="crispEdges">'+''.join(body)+'</svg>\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--user', default=os.environ.get('GITHUB_REPOSITORY_OWNER', 'Mr-friendly-Spy'))
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    end = now.date()
    start = end - timedelta(days=WINDOW-1)
    snapshot = normalize_calendar(fetch_calendar(args.user,start,now),args.user,start,end)
    image = render_svg(snapshot)
    # Generate both complete outputs before touching either tracked file.
    for path, content in [
        ('assets/pixel/contribution-activity.svg',image),
        ('assets/data/contribution-activity.json',json.dumps(snapshot,indent=2)+'\n'),
    ]:
        target = ROOT/path
        target.parent.mkdir(parents=True,exist_ok=True)
        temporary = target.with_suffix(target.suffix+'.tmp')
        temporary.write_text(content,encoding='utf-8')
        temporary.replace(target)
    print(f'Generated {WINDOW}-day contribution graph for {args.user}.')


if __name__ == '__main__':
    main()
