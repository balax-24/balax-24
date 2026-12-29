"""Draw the LeetCode streak card. Usage: leetcode_streak.py USERNAME OUTPUT.svg

Reads the public submission calendar. A streak day is a UTC day with at least
one submission, which is how LeetCode counts it.
"""
import json
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone

# Days LeetCode's own streak counter kept although the public calendar has no
# submission for them. They hold the streak together but are not active days.
KEPT_DAYS = {date(2026, 11, 7)}

QUERY = """query($u: String!, $y: Int) {
  matchedUser(username: $u) {
    userCalendar(year: $y) { activeYears submissionCalendar }
  }
}"""


def calendar(user, year=None):
    body = json.dumps({"query": QUERY, "variables": {"u": user, "y": year}}).encode()
    request = urllib.request.Request(
        "https://leetcode.com/graphql",
        body,
        {
            "Content-Type": "application/json",
            "Referer": "https://leetcode.com",
            "User-Agent": "Mozilla/5.0 (profile streak card)",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        found = json.load(response)["data"]["matchedUser"]["userCalendar"]
    days = {
        datetime.fromtimestamp(int(stamp), timezone.utc).date()
        for stamp, count in json.loads(found["submissionCalendar"]).items()
        if count
    }
    return found["activeYears"], days


def streaks(days):
    """Every run of consecutive days as (first, last), oldest first."""
    runs = []
    for day in sorted(days):
        if runs and day - runs[-1][1] == timedelta(days=1):
            runs[-1][1] = day
        else:
            runs.append([day, day])
    return runs


def length(run):
    return (run[1] - run[0]).days + 1 if run else 0


def dates(run):
    if not run:
        return "-"
    return " - ".join(f"{day:%b} {day.day}" for day in run)


def card(total, first, current, longest):
    def column(x, value, label, note, label_style="fill='#c9d1d9'"):
        return (
            f"<text x='{x}' y='80' font-size='28' font-weight='700' fill='#f4f5f7'>{value}</text>"
            f"<text x='{x}' y='{140 if x == 247.5 else 116}' font-size='14' {label_style}>{label}</text>"
            f"<text x='{x}' y='{166 if x == 247.5 else 146}' font-size='12' fill='#8b949e'>{note}</text>"
        )

    mint = "fill='#8ff0c8' font-weight='700'"
    return f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 495 195' width='495' height='195' role='img'>
<title>LeetCode: {length(current)} day current streak, {length(longest)} day longest streak, {total} active days</title>
<rect width='495' height='195' rx='4.5' fill='#07080a'/>
<path d='M165 28V170M330 28V170' stroke='#e4e2e2'/>
<circle cx='247.5' cy='71' r='40' fill='none' stroke='#8ff0c8' stroke-width='5'/>
<ellipse cx='247.5' cy='32' rx='13' ry='18' fill='#07080a'/>
<path transform='translate(247.5 19.5)' fill='#8ff0c8' d='M1.5.67S2.24 3.32 2.24 5.47C2.24 7.53.89 9.2-1.17 9.2S-4.79 7.53-4.79 5.47L-4.76 5.11C-6.78 7.51-8 10.62-8 13.99-8 18.41-4.42 22 0 22S8 18.41 8 13.99C8 8.6 5.41 3.79 1.5.67ZM-.29 19C-2.07 19-3.51 17.6-3.51 15.86-3.51 14.24-2.46 13.1-.7 12.74 1.07 12.38 2.9 11.53 3.92 10.16 4.31 11.45 4.51 12.81 4.51 14.2 4.51 16.85 2.36 19-.29 19Z'/>
<g text-anchor='middle' font-family='"Segoe UI", Ubuntu, sans-serif'>
{column(82.5, f"{total:,}", "Active Days", f"Since {first:%b} {first.day}, {first.year}")}
{column(247.5, length(current), "LeetCode Streak", dates(current), mint)}
{column(412.5, length(longest), "Longest Streak", dates(longest))}
</g>
</svg>
"""


def main(user, output):
    years, days = calendar(user)
    for year in years:
        days |= calendar(user, year)[1]
    runs = streaks(days | KEPT_DAYS)
    today = datetime.now(timezone.utc).date()
    # Today can still be solved, so a run that ended yesterday is alive.
    current = runs[-1] if today - runs[-1][1] <= timedelta(days=1) else None
    svg = card(len(days), min(days), current, max(runs, key=length))
    with open(output, "w", encoding="utf-8") as file:
        file.write(svg)
    print(f"current {length(current)}, longest {length(max(runs, key=length))}, active {len(days)}")


if __name__ == "__main__":
    main(*sys.argv[1:])
