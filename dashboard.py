"""Generate an offline pull request dashboard from GitHub CLI."""

import argparse
import datetime
import html
import json
import re
import subprocess
from pathlib import Path

QUERY = """
query($q:String!,$n:Int!) {
  search(query:$q,type:ISSUE,first:$n) {
    nodes { ... on PullRequest {
      number url title state isDraft reviewDecision updatedAt
      repository { nameWithOwner }
      comments {totalCount}
      commits(last:1){nodes{commit{statusCheckRollup{state}}}}
    }}
  }
}
"""


def fetch(author, n):
    if not re.fullmatch("[a-zA-Z0-9-]+", author):
        raise ValueError("Expected a GitHub username")
    out = subprocess.check_output(
        [
            "gh",
            "api",
            "graphql",
            "-f",
            "query=" + QUERY,
            "-f",
            f"q=is:pr is:public author:{author} sort:updated-desc",
            "-F",
            f"n={n}",
        ],
        text=True,
    )
    return json.loads(out)["data"]["search"]["nodes"]


def classify(pr):
    nodes = pr["commits"]["nodes"]
    ci = ((nodes[-1]["commit"]["statusCheckRollup"] if nodes else None) or {}).get(
        "state", "UNKNOWN"
    )
    review = pr["reviewDecision"] or "NO DECISION"
    if pr["state"] != "OPEN":
        status = pr["state"].title()
    elif ci in ("ERROR", "FAILURE") or review == "CHANGES_REQUESTED":
        status = "Needs work"
    elif pr["isDraft"]:
        status = "Draft"
    elif review == "APPROVED":
        status = "Approved"
    else:
        status = "Awaiting review"
    return status, review.replace("_", " ").title(), ci.title()


def render(author, prs):
    esc = html.escape
    cards = []
    groups = ["Needs work", "Awaiting review", "Draft", "Approved", "Merged", "Closed"]
    counts = dict.fromkeys(groups, 0)
    for row in prs:
        status, review, ci = classify(row)
        counts[status] += 1
        url = row["url"]
        if not url.startswith("https://github.com/"):
            raise ValueError("Unexpected pull request URL")
        cards.append(f"""<article data-state="{status}">
        <div><small>{esc(row["repository"]["nameWithOwner"])} &nbsp; #{row["number"]}</small>
        <h2><a href="{esc(url)}">{esc(row["title"])}</a></h2>
        <footer>CI · {esc(ci)} &nbsp; / &nbsp; {esc(review)} &nbsp; / &nbsp; {row["comments"]["totalCount"]} comments</footer></div>
        <aside><strong>{status}</strong><br><time>{esc(row["updatedAt"][:10])}</time></aside></article>""")
    buttons = "".join(
        f'<button data-group="{name}" aria-pressed="false">{name} · {count}</button>'
        for name, count in counts.items()
        if count
    )
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%d %b %Y · %H:%M UTC")
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Pull requests · {esc(author)}</title>
    <style>{Path(__file__).with_name("style.css").read_text()}</style>
    <main><header>GITHUB &nbsp; / &nbsp; @{esc(author)} <time>{now}</time></header>
    <h1>Pull requests</h1><input type="search" aria-label="Search pull requests" placeholder="Filter by repository, title or number">
    <nav><button data-group="" aria-pressed="true">All · {len(cards)}</button>{buttons}</nav>
    {"".join(cards)}<p id="empty" {"hidden" if cards else ""}>No matching pull requests.</p>
    </main><script>{Path(__file__).with_name("filter.js").read_text()}</script></html>"""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("author", nargs="?")
    p.add_argument("--limit", type=int, default=30)
    p.add_argument("--output", type=Path, default=Path("reports/index.html"))
    p.add_argument("--demo", action="store_true")
    a = p.parse_args()
    if not 1 <= a.limit <= 100:
        p.error("limit must be 1–100")
    try:
        if a.demo:
            user = "example"
            rows = json.loads(Path(__file__).with_name("sample.json").read_text())
        else:
            user = (
                a.author
                or subprocess.check_output(
                    ["gh", "api", "user", "--jq", ".login"], text=True
                ).strip()
            )
            rows = fetch(user, a.limit)
        report = render(user, rows)
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(report, encoding="utf-8")
        print(f"{len(rows)} pull requests · {a.output.resolve()}")
    except (subprocess.SubprocessError, OSError, ValueError, KeyError, TypeError) as e:
        p.exit(1, f"Report failed: {e}\n")


if __name__ == "__main__":
    main()
