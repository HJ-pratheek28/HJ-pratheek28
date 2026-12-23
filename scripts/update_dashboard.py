#!/usr/bin/env python3
"""Build a truthful public GitHub dashboard snapshot using the workflow token."""
import json, os, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
OWNER = os.environ.get("GITHUB_OWNER", "HJ-pratheek28")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
API = "https://api.github.com"

def request(url, payload=None):
    body = json.dumps(payload).encode() if payload else None
    headers = {"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"engineering-lab-dashboard"}
    if TOKEN: headers["Authorization"] = "Bearer " + TOKEN
    if body: headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode())

def graphql(query, variables):
    return request("https://api.github.com/graphql", {"query":query, "variables":variables})

def main():
    repos = request(f"{API}/users/{OWNER}/repos?per_page=100&sort=updated&type=owner")
    repos = [r for r in repos if not r.get("fork")]
    languages, compact = {}, []
    for r in repos:
        lang_url = r.get("languages_url")
        try:
            for name, size in request(lang_url).items():
                languages[name] = languages.get(name, 0) + size
        except Exception as exc:
            print("language lookup skipped:", r.get("name"), exc)
        compact.append({
            "name":r["name"],"html_url":r["html_url"],"description":r.get("description"),
            "language":r.get("language"),"stargazers_count":r.get("stargazers_count",0),
            "forks_count":r.get("forks_count",0),"stars":r.get("stargazers_count",0),
            "pushed_at":r.get("pushed_at"),"updated_at":r.get("updated_at")
        })
    compact.sort(key=lambda r:r.get("pushed_at") or "", reverse=True)
    events = []
    try:
        raw_events = request(f"{API}/users/{OWNER}/events/public?per_page=20")
        for e in raw_events[:10]:
            events.append({"label":e.get("type","Event").replace("Event",""),"repo":e.get("repo",{}).get("name",OWNER),"created_at":e.get("created_at")})
    except Exception as exc:
        print("events unavailable:", exc)
    # Public event feeds can be empty or rate-limited. Use real repository
    # push timestamps as a transparent activity fallback, never fabricated events.
    if not events:
        for r in compact[:8]:
            if r.get("pushed_at"):
                events.append({
                    "label":"Repository updated",
                    "repo":r["name"],
                    "created_at":r["pushed_at"]
                })
    days, contributions = [], 0
    query = """query($login:String!, $from:DateTime!, $to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
    now = datetime.now(timezone.utc)
    from_date = (now - timedelta(days=365)).isoformat()
    to_date = now.isoformat()
    try:
        result = graphql(query, {"login": OWNER, "from": from_date, "to": to_date})
        calendar = result.get("data",{}).get("user",{}).get("contributionsCollection",{}).get("contributionCalendar",{})
        contributions = calendar.get("totalContributions",0)
        for week in calendar.get("weeks",[]):
            for day in week.get("contributionDays",[]):
                days.append({"date":day["date"],"count":day["contributionCount"]})
    except Exception as exc:
        print("contribution calendar unavailable:", exc)
    snapshot = {
        "generated_at":now.isoformat(),
        "metrics":{"repositories":len(compact),"stars":sum(r["stargazers_count"] for r in compact),"forks":sum(r["forks_count"] for r in compact),"contributions":contributions},
        "repositories":compact[:30],"languages":languages,"contribution_days":days,"events":events,
        "note":"Public repository metrics. Contribution totals are subject to GitHub's contribution calendar visibility and workflow-token permissions."
    }
    os.makedirs("data",exist_ok=True)
    with open("data/dashboard.json","w",encoding="utf-8") as f: json.dump(snapshot,f,indent=2,ensure_ascii=False)
    print("Wrote dashboard snapshot:", len(compact), "repositories,", len(days), "contribution days")

if __name__ == "__main__": main()
