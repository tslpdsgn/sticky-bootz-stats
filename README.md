# STICKY BOOTZ · FC27 Clubs Stats Hub

Fan-made stats site for the STICKY BOOTZ Pro Clubs squad. Not affiliated with EA SPORTS.

**Clubmates:** open the site, pick your gamertag in the **Player** menu, and pick a **Time span**.
Tip: add `?player=YourGamertag` to the link to open straight to your stats.

## How it works
- `fc27_sync.py` runs on one Mac every 3 hours, pulls the club's recent league and
  playoff matches from EA's unofficial Pro Clubs data, and adds new ones to `fc27_matches.csv`.
- `index.html` is the site. On GitHub Pages it loads `fc27_matches.csv` automatically.
- EA only shows the last 10 matches per type, so history builds up from when the saver started.

## Updating the site (club admin)
- Manual: in GitHub Desktop, commit `fc27_matches.csv` and click **Push origin**.
- Automatic: set `AUTO_PUSH = True` in `fc27_sync.py` (needs command-line git signed in to GitHub).

Data comes from EA's public but unofficial endpoints and may break after game updates.
