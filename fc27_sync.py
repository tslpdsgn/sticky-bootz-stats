#!/usr/bin/env python3
"""
FC27 Clubs match saver for STICKY BOOTZ / that59FIFTYguy.
Checks EA's Pro Clubs data for recent matches and adds any new ones to
fc27_matches.csv (which your FC27 Clubs Stats Hub can import).
Fan-made. Not affiliated with EA SPORTS. Uses EA's unofficial public data,
which can change without notice. Please keep the schedule gentle (every few hours).
"""
import csv, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime

# ---- Settings ----------------------------------------------------------
CLUB_NAME = "STICKY BOOTZ"
GAMERTAG = "that59FIFTYguy"
ALL_CLUBMATES = True   # False = only save GAMERTAG's matches
PLATFORM = "common-gen5"          # PS5 / Xbox Series X|S / PC
MATCH_TYPES = ["leagueMatch", "playoffMatch"]   # add "friendlyMatch" to include friendlies
HERE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(HERE, "fc27_matches.csv")
LOG_PATH = os.path.join(HERE, "fc27_sync_log.txt")
AUTO_PUSH = False  # True = upload new matches to GitHub automatically (see README)
# -------------------------------------------------------------------------

BASE = "https://proclubs.ea.com/api/fc/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.ea.com/",
    "Origin": "https://www.ea.com",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-site",
    "sec-ch-ua": '"Chromium";v="131", "Not_A Brand";v="24", "Google Chrome";v="131"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"macOS"',
    "Connection": "keep-alive",
}
# If the community-maintained fc-clubs-api package is installed, use its
# up-to-date browser headers instead (pip3 install fc-clubs-api).
try:
    from fc_clubs_api import HEADERS as _COMMUNITY_HEADERS
    HEADERS = dict(_COMMUNITY_HEADERS)
except Exception:
    pass

COLS = ["id", "player", "date", "type", "pos", "res", "rating", "g", "a", "sh", "sot", "pm", "pa",
        "tackles", "mom", "score", "opponent", "tackles_won", "interceptions", "blocked_crosses", "recover_def", "recover_mid", "recover_att"]

def log(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M} {msg}"
    print(line)
    with open(LOG_PATH, "a") as f:
        f.write(line + "\n")

def get(endpoint, **params):
    url = BASE + endpoint + "?" + urllib.parse.urlencode({"platform": PLATFORM, **params})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=20) as r:
                return json.loads(r.read().decode("utf-8") or "null")
        except urllib.error.HTTPError as e:
            if e.code == 403 and attempt == 2:
                raise SystemExit("EA answered 403 (blocked). Try: pip3 install fc-clubs-api  then run again.")
            if attempt == 2:
                raise
        except Exception:
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))

def num(v, default=0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default

def find_club_id():
    results = get("allTimeLeaderboard/search", clubName=CLUB_NAME) or []
    for c in results:
        name = (c.get("clubName") or (c.get("clubInfo") or {}).get("name") or "").strip()
        if name.lower() == CLUB_NAME.lower():
            global CLUB_SEARCH
            CLUB_SEARCH = c
            return str(c.get("clubId") or (c.get("clubInfo") or {}).get("clubId"))
    names = [c.get("clubName") for c in results]
    raise SystemExit(f"Couldn't find a club named exactly '{CLUB_NAME}'. Close matches: {names}")

CLUB_SEARCH = {}

def hexcolor(v):
    try:
        return "#%06x" % (int(v) & 0xFFFFFF)
    except (TypeError, ValueError):
        return None

def region(n):
    try:
        n, code = int(n), ""
        while n > 0:
            code = chr(n % 256) + code
            n //= 256
        return code
    except (TypeError, ValueError):
        return ""

def save_club(club_id):
    """Writes club.json: name, kit colours, division, rating and record for the site."""
    info = CLUB_SEARCH.get("clubInfo") or {}
    try:
        info = (get("clubs/info", clubIds=club_id) or {}).get(club_id) or info
    except Exception:
        pass
    overall = {}
    try:
        o = get("clubs/overallStats", clubIds=club_id) or []
        overall = o[0] if o else {}
    except Exception:
        pass
    kit = info.get("customKit") or {}
    src = {**CLUB_SEARCH, **{k: v for k, v in overall.items() if v not in (None, "")}}
    def n(k):
        try:
            return int(float(src.get(k)))
        except (TypeError, ValueError):
            return None
    club = {
        "updated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "name": info.get("name") or CLUB_SEARCH.get("clubName") or CLUB_NAME,
        "colors": [c for c in (hexcolor(kit.get(f"kitColor{i}")) for i in range(1, 5)) if c],
        "crestColor": hexcolor(kit.get("crestColor")),
        "region": region(info.get("regionId")),
        "currentDivision": n("currentDivision"),
        "bestDivision": n("bestDivision"),
        "reputationTier": n("reputationtier"),
        "skillRating": n("skillRating"),
        "gamesPlayed": n("gamesPlayed"), "wins": n("wins"), "ties": n("ties"), "losses": n("losses"),
        "goals": n("goals"), "goalsAgainst": n("goalsAgainst"), "promotions": n("promotions"),
    }
    with open(os.path.join(HERE, "club.json"), "w") as f:
        json.dump(club, f, indent=1)

def load_existing():
    if not os.path.exists(CSV_PATH):
        return {}
    with open(CSV_PATH, newline="") as f:
        rows = {}
        for row in csv.DictReader(f):
            if not row.get("player"):           # file from the older version
                row["player"] = GAMERTAG
                row["id"] = f'{row["id"]}-{GAMERTAG.lower()}'
            rows[row["id"]] = row
        return rows

def main():
    club_id = find_club_id()
    try:
        save_club(club_id)
    except Exception as e:
        log(f"Club info skipped: {e}")
    rows = load_existing()
    added = 0
    # Preserve original EA event aggregates for later validation, without guessing their meaning.
    events_path = os.path.join(HERE, "fc27_raw_events.json")
    try:
        with open(events_path, encoding="utf-8") as f:
            raw_events = json.load(f)
        if not isinstance(raw_events, dict): raw_events = {}
    except (FileNotFoundError, ValueError):
        raw_events = {}
    for mtype in MATCH_TYPES:
        matches = get("clubs/matches", clubIds=club_id, matchType=mtype, maxResultCount=10) or []
        for m in matches:
            mid = str(m.get("matchId"))
            if not mid:
                continue
            players = (m.get("players") or {}).get(club_id) or {}
            for me in players.values():
              name = (me.get("playername") or "").strip()
              if not name or (not ALL_CLUBMATES and name.lower() != GAMERTAG.lower()):
                  continue
              rid = f"{mid}-{name.lower()}"
              event_fields = {k: v for k, v in me.items() if k.startswith("match_event_aggregate_")}
              if event_fields:
                  raw_events[rid] = {"matchId": mid, "player": name, "type": mtype,
                                     "aggregates": event_fields}
              if rid in rows:
                  continue
              clubs = m.get("clubs") or {}
              ours = clubs.get(club_id) or {}
              opp_id = next((k for k in clubs if k != club_id), None)
              opp = clubs.get(opp_id) or {}
              gf, ga = int(num(ours.get("goals"))), int(num(ours.get("goalsAgainst", opp.get("goals"))))
              res = "W" if gf > ga else "L" if gf < ga else "D"
              shots = int(num(me.get("shots")))
              goals = int(num(me.get("goals")))
              rows[rid] = {
                  "id": rid,
                  "player": name,
                  "date": datetime.fromtimestamp(num(m.get("timestamp"))).strftime("%Y-%m-%d %H:%M"),
                  "type": mtype.replace("Match", ""),
                  "pos": (me.get("pos") or "").upper(),
                  "res": res,
                  "rating": round(num(me.get("rating")), 2),
                  "g": goals,
                  "a": int(num(me.get("assists"))),
                  "sh": shots,
                  "sot": "",  # EA doesn't clearly report shots on target; left blank
                  "pm": int(num(me.get("passesmade"))),
                  "pa": int(num(me.get("passattempts"))),
                  "tackles": int(num(me.get("tacklesmade"))),
                  "mom": int(num(me.get("mom"))),
                  "score": f"{gf}-{ga}",
                  "opponent": ((opp.get("details") or {}).get("name") or "").replace(",", " "),
              }
              added += 1
    if raw_events:
        tmp_events = events_path + ".tmp"
        with open(tmp_events, "w", encoding="utf-8") as f:
            json.dump(raw_events, f, indent=1, ensure_ascii=False)
        os.replace(tmp_events, events_path)
        log(f"Raw EA event aggregates preserved for {len(raw_events)} player-match records (unverified mappings).")
    # Community-decoded counters; treat as provisional pending match-by-match validation.
    event_codes = {"tackles_won": "0", "interceptions": "6", "blocked_crosses": "156",
                   "recover_def": "108", "recover_mid": "109", "recover_att": "110"}
    for rid, row in rows.items():
        source = raw_events.get(rid)
        if not source:
            continue  # Keep historical blanks as unknown, never as zero.
        values = {}
        for packed in source.get("aggregates", {}).values():
            if not isinstance(packed, str): continue
            for part in packed.split(","):
                try:
                    key, value = part.split(":", 1)
                    values[key] = values.get(key, 0) + int(value)
                except (ValueError, TypeError): pass
        for column, code in event_codes.items():
            row[column] = values.get(code, 0)
    ordered = sorted(rows.values(), key=lambda r: r["date"])
    tmp = CSV_PATH + ".tmp"
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(ordered)
    os.replace(tmp, CSV_PATH)
    log(f"OK: {added} new player-match line(s) saved, {len(ordered)} total.")
    if AUTO_PUSH and added:
        push()

def push():
    import subprocess
    try:
        run = lambda *a: subprocess.run(["git", "-C", HERE, *a], check=True, capture_output=True, text=True, timeout=60)
        run("add", "fc27_matches.csv", "club.json")
        run("commit", "-m", f"Match update {datetime.now():%Y-%m-%d %H:%M}")
        run("push")
        log("Uploaded to GitHub.")
    except Exception as e:
        log(f"GitHub upload skipped: {getattr(e, 'stderr', '') or e}")

if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        log(f"STOPPED: {e}")
    except Exception as e:
        log(f"FAILED: {type(e).__name__}: {e} (EA may be blocking or down; it will retry next run)")
