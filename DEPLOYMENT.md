# Engineering Lab — GitHub Pages deployment

The profile README is available immediately on GitHub. The companion site is a static website deployed from this repository by GitHub Actions.

## One-time repository setting

A repository owner must enable Pages once:

1. Open **Settings → Pages** in this repository.
2. Under **Build and deployment**, set **Source** to **GitHub Actions**.
3. Save the setting.
4. Open **Actions → Deploy Engineering Lab to GitHub Pages** and run **Run workflow** if a deployment has not started automatically.

The workflow cannot enable Pages itself when the repository's Actions token lacks the repository-administration permission required to create the Pages site. The workflow deliberately does not request broader permissions.

## Deployment URL

https://hj-pratheek28.github.io/HJ-pratheek28/

## Data pipeline

- `scripts/update_dashboard.py` collects public repository metadata, per-repository language byte counts, public events, and the GitHub contribution calendar.
- `data/dashboard.json` is a generated snapshot consumed by the static site.
- `.github/workflows/update-dashboard.yml` refreshes the snapshot daily and on relevant source changes.
- `.github/workflows/deploy-pages.yml` validates local assets, JSON structure, and JavaScript syntax before deploying.
- Local visit counts are stored in each visitor's own browser and are not sent to a server or aggregated globally.

## Troubleshooting

- If the Pages workflow fails at **Configure Pages** with a 404 or permission error, check the one-time Pages setting above.
- If the dashboard says its snapshot is unavailable, inspect the **Update engineering dashboard** workflow and the latest commit to `data/dashboard.json`.
- Metrics are limited to public data visible to the workflow token. Do not interpret language bytes or repository counts as skill ratings.
