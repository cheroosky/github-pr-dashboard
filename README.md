# GitHub PR Dashboard

Make an offline, searchable HTML snapshot of public pull requests across repositories. Filter by review state and check the latest commit’s CI status.

```sh
python3 dashboard.py --demo
python3 dashboard.py
python3 dashboard.py octocat --limit 50 --output reports/octocat.html
python3 -m unittest
```

Open reports/index.html in a browser. The demo and tests use only Python 3.10+. Live mode needs GitHub CLI with gh auth login. Omitting the username selects the signed-in user. Rerun to refresh the snapshot.

The report covers 1–100 most recently updated public PRs. Failed CI or requested changes take precedence over draft or approval status on open PRs. Awaiting review means there is no decisive review status. Approval does not imply mergeability. Comment totals exclude inline review threads. No tokens or remote assets are embedded.
