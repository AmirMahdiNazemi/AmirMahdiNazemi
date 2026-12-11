"""Data layer: GitHub GraphQL fetchers, demo data and metric computation (stdlib only)."""
import json
import math
import random
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import date, datetime, timedelta, timezone

API = "https://api.github.com/graphql"
WEEKDAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


# --------------------------------------------------------------------------- HTTP

def gql(query: str, variables: dict, token: str, retries: int = 3) -> dict:
    body = json.dumps({"query": query, "variables": variables}).encode()
    last = None
    for attempt in range(retries):
        req = urllib.request.Request(
            API,
            data=body,
            headers={
                "Authorization": f"bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "profile-radar-kit",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                payload = json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                raise SystemExit(
                    f"GitHub rejected the token (HTTP {e.code}). Check the RADAR_TOKEN secret / permissions."
                )
            last = e
        except (urllib.error.URLError, TimeoutError) as e:
            last = e
        else:
            if payload.get("errors") and not payload.get("data"):
                raise SystemExit(f"GraphQL error: {payload['errors']}")
            return payload
        time.sleep(2 * (attempt + 1))
    raise SystemExit(f"GitHub API unreachable: {last}")


# --------------------------------------------------------------------------- metrics

def sunday_index(d: date) -> int:
    return (d.weekday() + 1) % 7


def compute_metrics(counts: dict, today: date) -> dict:
    first = min(counts)
    series = [(first + timedelta(days=i), 0) for i in range((today - first).days + 1)]
    series = [(d, counts.get(d, 0)) for d, _ in series]
    total = sum(c for _, c in series)
    active = sum(1 for _, c in series if c > 0)

    longest = run = 0
    for _, c in series:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)

    current, i = 0, len(series) - 1
    if series[i][1] == 0:  # today may still be empty
        i -= 1
    while i >= 0 and series[i][1] > 0:
        current += 1
        i -= 1

    peak_d, peak_c = max(series, key=lambda x: (x[1], x[0]))
    weekday = [0] * 7
    for d, c in series:
        weekday[sunday_index(d)] += c

    by_month = Counter()
    for d, c in series:
        by_month[(d.year, d.month)] += c
    months = []
    for k in range(11, -1, -1):
        mm, yy = today.month - k, today.year
        while mm <= 0:
            mm += 12
            yy -= 1
        months.append([MONTHS[mm - 1], by_month[(yy, mm)]])

    vals = sorted(c for _, c in series if c > 0)

    def q(p):
        return vals[min(len(vals) - 1, int(p * len(vals)))] if vals else 0

    return {
        "total": total,
        "active": active,
        "span": len(series),
        "longest": longest,
        "current": current,
        "peak": {"date": peak_d.isoformat(), "count": peak_c},
        "weekday": weekday,
        "months": months,
        "last30": [c for _, c in series[-30:]],
        "thresholds": [q(0.25), q(0.5), q(0.75)],
    }


def top_langs(sizes: dict, n: int = 5) -> list:
    total = sum(sizes.values()) or 1
    items = sorted(sizes.items(), key=lambda kv: -kv[1])
    out = [[k.upper(), v / total] for k, v in items[:n]]
    rest = sum(v for _, v in items[n:])
    if rest:
        out.append(["OTHER", rest / total])
    return out


def _dm(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]}"


def build_report(kind, login, name, counts, today, extra, cfg) -> dict:
    m = compute_metrics(counts, today)
    best_wd = max(range(7), key=lambda i: m["weekday"][i])
    avg = m["total"] / m["active"] if m["active"] else 0
    pct = round(100 * m["active"] / m["span"]) if m["span"] else 0

    streak = [
        ["CURRENT STREAK", str(m["current"]), "DAYS", "ENDING TODAY" if m["current"] else "START ONE TODAY"],
        ["LONGEST STREAK", str(m["longest"]), "DAYS", "LAST 12 MONTHS"],
    ]
    peak = ["PEAK DAY", str(m["peak"]["count"]), "COMMITS" if kind == "org" else "EVENTS", _dm(m["peak"]["date"])]

    if kind == "org":
        include_private = bool(cfg.get("include_private", False))
        private_repos = int(extra.get("private_repos", 0) or 0)
        if include_private:
            scope_unit = "ALL REPOS"
            scope_sub = f"{private_repos} PRIVATE INCLUDED" if private_repos else "NO PRIVATE ACCESS"
        else:
            scope_unit = "PUBLIC"
            scope_sub = f"{extra['active_repos_30d']} ACTIVE / 30D"
        top = extra.get("top_repo") or ["—", 0]
        tiles = [
            ["REPOSITORIES", str(extra["repos"]), scope_unit, scope_sub],
            ["STARS", f"{extra['stars']:,}", "TOTAL", "ACROSS ALL REPOS"],
            ["TOP REPO", f"{int(top[1]):,}", "COMMITS", str(top[0]).upper()[:18]],
            ["CONTRIBUTORS", str(extra["contributors"]), "PEOPLE", "COMMITTED IN 12 MO"],
            streak[0],
            peak,
        ]
        center = {"top": "TOTAL", "value": m["total"], "label": "COMMITS", "sub": "LAST 12 MONTHS"}
        breakdown = [
            ["COMMITS", m["total"]],
            ["PRS MERGED", extra["prs_merged"]],
            ["ISSUES OPENED", extra["issues"]],
        ]
        members = f"MEMBERS {extra['members']}  ·  " if extra.get("members") is not None else ""
        meta = f"{members}REPOS {extra['repos']}  ·  STARS {extra['stars']:,}"
    else:
        tiles = streak + [
            peak,
            ["ACTIVE DAYS", str(m["active"]), f"/ {m['span']}", f"{pct}% OF THE YEAR"],
            ["AVG / ACTIVE DAY", f"{avg:.1f}", "EVENTS", "WHEN YOU SHIP"],
            ["BEST WEEKDAY", WEEKDAYS[best_wd], "", f"{m['weekday'][best_wd]:,} EVENTS"],
        ]
        center = {"top": "TOTAL", "value": m["total"], "label": "CONTRIBUTIONS", "sub": "LAST 12 MONTHS"}
        breakdown = [
            ["COMMITS", extra["commits"]],
            ["PULL REQUESTS", extra["prs"]],
            ["CODE REVIEWS", extra["reviews"]],
            ["ISSUES", extra["issues"]],
        ]
        if extra.get("private"):
            breakdown.append(["PRIVATE", extra["private"]])
        meta = f"STARS {extra['stars']:,}  ·  FOLLOWERS {extra['followers']:,}  ·  REPOS {extra['repos']}"

    return {
        "kind": kind,
        "login": login,
        "name": name or login,
        "today": today.isoformat(),
        "synced": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "counts": {d.isoformat(): c for d, c in counts.items()},
        "thresholds": m["thresholds"],
        "peak": m["peak"],
        "center": center,
        "tiles": tiles,
        "breakdown": breakdown,
        "languages": top_langs(extra.get("langs", {})),
        "weekday": m["weekday"],
        "months": m["months"],
        "last30": m["last30"],
        "meta": meta,
    }


# --------------------------------------------------------------------------- GitHub: user

USER_Q = """
query($login:String!,$from:DateTime!,$to:DateTime!){
  user(login:$login){
    name login
    followers{ totalCount }
    repositories(ownerAffiliations:OWNER,isFork:false,first:100,orderBy:{field:PUSHED_AT,direction:DESC}){
      totalCount
      nodes{ stargazerCount languages(first:6,orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name } } } }
    }
    contributionsCollection(from:$from,to:$to){
      totalCommitContributions totalPullRequestContributions
      totalPullRequestReviewContributions totalIssueContributions restrictedContributionsCount
      contributionCalendar{ weeks{ contributionDays{ date contributionCount } } }
    }
  }
}
"""


def fetch_user(login: str, token: str, cfg: dict) -> dict:
    now = datetime.now(timezone.utc)
    today = now.date()
    start = datetime.combine(today - timedelta(days=364), datetime.min.time(), tzinfo=timezone.utc)
    data = gql(
        USER_Q,
        {"login": login, "from": start.isoformat(), "to": now.isoformat()},
        token,
    )["data"]["user"]
    if not data:
        raise SystemExit(f"User {login!r} not found.")
    cc = data["contributionsCollection"]
    counts = {}
    for week in cc["contributionCalendar"]["weeks"]:
        for day in week["contributionDays"]:
            d = date.fromisoformat(day["date"])
            if d <= today:
                counts[d] = day["contributionCount"]
    langs, stars = Counter(), 0
    for repo in data["repositories"]["nodes"]:
        stars += repo["stargazerCount"]
        for edge in repo["languages"]["edges"]:
            langs[edge["node"]["name"]] += edge["size"]
    extra = {
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "reviews": cc["totalPullRequestReviewContributions"],
        "issues": cc["totalIssueContributions"],
        "private": cc["restrictedContributionsCount"],
        "stars": stars,
        "followers": data["followers"]["totalCount"],
        "repos": data["repositories"]["totalCount"],
        "langs": dict(langs),
    }
    return build_report("user", login, data.get("name"), counts, today, extra, cfg)


# --------------------------------------------------------------------------- GitHub: organisation

ORG_REPOS_Q = """
query($login:String!,$cursor:String){
  organization(login:$login){
    name login
    membersWithRole{ totalCount }
    repositories(first:100,after:$cursor,%PRIVACY%isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){
      pageInfo{ hasNextPage endCursor }
      nodes{
        name isArchived visibility stargazerCount forkCount pushedAt
        languages(first:6,orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name } } }
      }
    }
  }
}
"""

ORG_HISTORY_Q = """
query($owner:String!,$name:String!,$since:GitTimestamp!,$cursor:String){
  repository(owner:$owner,name:$name){
    defaultBranchRef{ target{ ... on Commit {
      history(since:$since,first:100,after:$cursor){
        pageInfo{ hasNextPage endCursor }
        nodes{ committedDate author{ name user{ login } } }
      }
    } } }
  }
}
"""

ORG_SEARCH_Q = """
query($prs:String!,$issues:String!){
  prs: search(query:$prs,type:ISSUE){ issueCount }
  issues: search(query:$issues,type:ISSUE){ issueCount }
}
"""


def fetch_org(login: str, token: str, cfg: dict) -> dict:
    now = datetime.now(timezone.utc)
    today = now.date()
    since_d = today - timedelta(days=364)
    since = datetime.combine(since_d, datetime.min.time(), tzinfo=timezone.utc).isoformat()
    include_private = bool(cfg.get("include_private", False))
    max_pages = int(cfg.get("max_history_pages", 15))

    repos, cursor, org = [], None, None
    query = ORG_REPOS_Q.replace("%PRIVACY%", "" if include_private else "privacy:PUBLIC,")
    # The default Actions token has no read:org access, and asking for
    # membersWithRole makes the whole organisation node come back null.
    # Member count is optional (None below), so retry without it.
    include_members = True
    while True:
        q = query if include_members else query.replace("membersWithRole{ totalCount }", "")
        data = gql(q, {"login": login, "cursor": cursor}, token)["data"]["organization"]
        if not data and include_members:
            include_members = False
            continue
        if not data:
            raise SystemExit(f"Organisation {login!r} not found.")
        org = data
        repos += data["repositories"]["nodes"]
        info = data["repositories"]["pageInfo"]
        if not info["hasNextPage"] or len(repos) >= 300:
            break
        cursor = info["endCursor"]

    counts, authors, langs = Counter(), set(), Counter()
    per_repo = {}
    stars = forks = active30 = private_repos = 0
    cutoff30 = (now - timedelta(days=30)).isoformat()
    for repo in repos:
        stars += repo["stargazerCount"]
        forks += repo["forkCount"]
        if repo.get("visibility") == "PRIVATE":
            private_repos += 1
        for edge in repo["languages"]["edges"]:
            langs[edge["node"]["name"]] += edge["size"]
        if repo["pushedAt"] and repo["pushedAt"] >= cutoff30:
            active30 += 1
        if repo["pushedAt"] and repo["pushedAt"] < since:
            continue  # nothing in the window
        cur = None
        for _ in range(max_pages):
            res = gql(
                ORG_HISTORY_Q,
                {"owner": login, "name": repo["name"], "since": since, "cursor": cur},
                token,
            )["data"]["repository"]
            ref = res and res.get("defaultBranchRef")
            hist = ref and ref["target"] and ref["target"].get("history")
            if not hist:
                break
            for node in hist["nodes"]:
                d = date.fromisoformat(node["committedDate"][:10])
                if since_d <= d <= today:
                    counts[d] += 1
                    per_repo[repo["name"]] = per_repo.get(repo["name"], 0) + 1
                a = node["author"] or {}
                who = (a.get("user") or {}).get("login") or a.get("name")
                if who:
                    authors.add(who)
            if not hist["pageInfo"]["hasNextPage"]:
                break
            cur = hist["pageInfo"]["endCursor"]

    scope = "" if include_private else " is:public"
    found = gql(
        ORG_SEARCH_Q,
        {
            "prs": f"org:{login} is:pr is:merged merged:>={since_d}{scope}",
            "issues": f"org:{login} is:issue created:>={since_d}{scope}",
        },
        token,
    )["data"]

    full = {since_d + timedelta(days=i): 0 for i in range(365)}
    for d, c in counts.items():
        full[d] = c
    extra = {
        "repos": len(repos),
        "private_repos": private_repos,
        "top_repo": list(max(per_repo.items(), key=lambda kv: kv[1])) if per_repo else None,
        "stars": stars,
        "forks": forks,
        "members": (org.get("membersWithRole") or {}).get("totalCount"),  # None if the token cannot see it
        "contributors": len(authors),
        "active_repos_30d": active30,
        "prs_merged": found["prs"]["issueCount"],
        "issues": found["issues"]["issueCount"],
        "langs": dict(langs),
    }
    return build_report("org", login, org.get("name"), full, today, extra, cfg)


# --------------------------------------------------------------------------- demo data

def demo_report(cfg: dict, today: date) -> dict:
    kind = cfg.get("kind", "user")
    rnd = random.Random(7 if kind == "user" else 21)
    counts = {}
    start = today - timedelta(days=364)
    burst_start = start + timedelta(days=rnd.randint(70, 110))
    for i in range(365):
        d = start + timedelta(days=i)
        wd = sunday_index(d)
        wave = 0.5 + 0.5 * math.sin(i / 365 * 6.1 * math.pi + 1.2)
        p = (0.66 if 1 <= wd <= 5 else 0.3) * (0.35 + wave)
        n = 0
        if rnd.random() < p:
            n = 1 + int(rnd.expovariate(1 / (2.0 + 6.0 * wave)))
        if 0 <= (d - burst_start).days < 12:
            n = max(n, rnd.randint(8, 40))
        if i == 362:
            n = max(n, 5)
        counts[d] = min(n, 60)
    counts[burst_start + timedelta(days=5)] = 117
    if kind == "org":
        extra = {
            "repos": 17, "private_repos": 15, "top_repo": ["demo-prime", 412],
            "stars": 1280, "forks": 214, "members": 9, "contributors": 7,
            "active_repos_30d": 6, "prs_merged": 311, "issues": 142,
            "langs": {"Python": 520, "TypeScript": 430, "Go": 180, "Shell": 70, "Rust": 90, "HCL": 30},
        }
        # commits only
        return build_report("org", cfg.get("login", "demo"), cfg.get("display_name", "Demo"), counts, today, extra, cfg)
    total = sum(counts.values())
    extra = {
        "commits": int(total * 0.78), "prs": int(total * 0.1), "reviews": int(total * 0.07),
        "issues": int(total * 0.05), "private": int(total * 0.12),
        "stars": 164, "followers": 38, "repos": 27,
        "langs": {"Python": 410, "TypeScript": 360, "JavaScript": 140, "Shell": 60, "Go": 90, "CSS": 40},
    }
    return build_report("user", cfg.get("login", "demo"), cfg.get("display_name", "Demo"), counts, today, extra, cfg)
