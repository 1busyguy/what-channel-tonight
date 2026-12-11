"""/tonight/ page: every game today (ET) across leagues, with a "My services" filter map and live-score hooks.

Channel -> service availability is deliberately conservative:
  "y" = the service carries that national channel/stream nationwide,
  "m" = maybe (market, tier or add-on dependent) -> shown as "check your provider".
Anything not listed here (regional sports networks, local stations, team apps, unknown names) is "m" for every
service, never "y".
"""
import datetime as dt
import os

# Extra feeds fetched only for /tonight/ (no hub or team pages are generated for these).
EXTRA_LEAGUES = [
    {"key": "cbb", "name": "Men's College Basketball", "short": "College Hoops", "sport": "basketball",
     "league": "mens-college-basketball", "params": {"groups": 50}, "noun": "game", "guide_prefix": "college-basketball-tv-schedule"},
    {"key": "mls", "name": "MLS", "short": "MLS", "sport": "soccer", "league": "usa.1", "noun": "match", "guide_prefix": "mls-"},
    {"key": "epl", "name": "Premier League", "short": "Premier League", "sport": "soccer", "league": "eng.1", "noun": "match",
     "guide_prefix": "premier-league-tv-schedule"},
    {"key": "ucl", "name": "UEFA Champions League", "short": "Champions League", "sport": "soccer", "league": "uefa.champions",
     "noun": "match", "guide_prefix": "champions-league"},
]
ORDER = ["nfl", "college-football", "nba", "cbb", "nhl", "mlb", "mls", "epl", "ucl", "nascar"]

FILTERS = [  # (group, key, label)
    ("Channels I get", "ota", "Antenna / local ABC, CBS, FOX, NBC"),
    ("Channels I get", "cable", "Cable or satellite TV"),
    ("Channels I get", "espn", "ESPN, ESPN2, ESPNU"),
    ("Channels I get", "secacc", "SEC Network / ACC Network"),
    ("Channels I get", "tnt", "TNT, TBS, truTV"),
    ("Channels I get", "fs1", "FS1"),
    ("Channels I get", "btn", "Big Ten Network"),
    ("Channels I get", "cbssn", "CBS Sports Network"),
    ("Channels I get", "usa", "USA Network"),
    ("Channels I get", "nflnet", "NFL Network"),
    ("Channels I get", "nbatv", "NBA TV"),
    ("Channels I get", "nhlnet", "NHL Network"),
    ("Streaming I have", "youtube-tv", "YouTube TV"),
    ("Streaming I have", "hulu-live", "Hulu + Live TV"),
    ("Streaming I have", "fubo", "Fubo"),
    ("Streaming I have", "sling", "Sling TV"),
    ("Streaming I have", "directv-stream", "DIRECTV Stream"),
    ("Streaming I have", "espn-app", "ESPN app (ESPN+ / Unlimited)"),
    ("Streaming I have", "prime-video", "Prime Video"),
    ("Streaming I have", "peacock", "Peacock"),
    ("Streaming I have", "paramount-plus", "Paramount+"),
    ("Streaming I have", "hbo-max", "HBO Max"),
    ("Streaming I have", "fox-one", "FOX One"),
    ("Streaming I have", "disney-plus", "Disney+"),
    ("Streaming I have", "netflix", "Netflix"),
    ("Streaming I have", "apple-tv", "Apple TV"),
]
ALL_KEYS = [k for _, k, _ in FILTERS]
LIVE5 = ["youtube-tv", "hulu-live", "fubo", "directv-stream"]


def _m(yes, maybe=()):
    return {**{k: "y" for k in yes}, **{k: "m" for k in maybe}}


BCAST = ["ota", "cable", "youtube-tv", "hulu-live", "fubo", "directv-stream"]
ESPNF = ["espn", "cable", "espn-app", "sling"] + LIVE5
CHANNELS = {
    "ABC": _m(BCAST),
    "CBS": _m(BCAST + ["paramount-plus"]),
    "FOX": _m(BCAST + ["fox-one"], ["sling"]),
    "NBC": _m(BCAST + ["peacock"], ["sling"]),
    "CW": _m(["ota", "cable", "youtube-tv", "hulu-live", "directv-stream"], ["fubo"]),
    "ESPN": _m(ESPNF), "ESPN2": _m(ESPNF), "ESPNU": _m(ESPNF), "ESPNEWS": _m(ESPNF),
    "SEC NETWORK": _m(["secacc", "cable", "espn-app"] + LIVE5, ["sling"]),
    "ACC NETWORK": _m(["secacc", "cable", "espn-app"] + LIVE5, ["sling"]),
    "ESPN+": _m(["espn-app"], ["hulu-live"]), "ESPN UNLIMITED": _m(["espn-app"], ["hulu-live"]),
    "SECN+": _m(["espn-app"]), "ACCNX": _m(["espn-app"]),
    "TNT": _m(["tnt", "cable", "hbo-max", "youtube-tv", "hulu-live", "sling", "directv-stream"]),
    "FS1": _m(["fs1", "cable", "fox-one", "sling"] + LIVE5),
    "FS2": _m([], ["cable", "fox-one"] + LIVE5),
    "BTN": _m(["btn", "cable"] + LIVE5, ["fox-one", "sling"]),
    "CBSSN": _m(["cbssn", "cable", "youtube-tv", "fubo", "directv-stream"], ["paramount-plus"]),
    "USA NETWORK": _m(["usa", "cable", "sling"] + LIVE5),
    "NFL NETWORK": _m(["nflnet", "cable", "youtube-tv", "fubo", "sling", "directv-stream"], ["hulu-live"]),
    "NBA TV": _m(["nbatv"], ["cable", "youtube-tv", "sling", "directv-stream"]),
    "NHL NETWORK": _m(["nhlnet"], ["cable", "youtube-tv", "fubo", "sling", "directv-stream"]),
    "NBCSN": _m([], ["cable", "youtube-tv", "fubo", "directv-stream", "peacock"]),
    "PRIME VIDEO": _m(["prime-video"]),
    "PEACOCK": _m(["peacock"]),
    "PARAMOUNT+": _m(["paramount-plus"]),
    "HBO MAX": _m(["hbo-max"]),
    "NETFLIX": _m(["netflix"]),
    "APPLE TV": _m(["apple-tv"]),
    "DISNEY+": _m(["disney-plus"], ["espn-app"]),
    "HULU": _m(["hulu-live"]),
}
ALIASES = {"FOX": "FOX", "THE CW": "CW", "SECN": "SEC NETWORK", "ACCN": "ACC NETWORK", "TBS": "TNT", "TRUTV": "TNT",
           "BIG TEN NETWORK": "BTN", "CBS SPORTS NETWORK": "CBSSN", "USA NET": "USA NETWORK", "NFL NET": "NFL NETWORK",
           "NHL NET": "NHL NETWORK", "AMAZON PRIME VIDEO": "PRIME VIDEO", "MAX": "HBO MAX", "APPLE TV+": "APPLE TV",
           "MLS SEASON PASS": "APPLE TV"}
PAY_TV = ["cable", "sling"] + LIVE5
MAYBE_PAYTV = {k: "m" for k in PAY_TV}                      # regional sports nets, unknown national channels, TV TBA
MAYBE_LOCAL_OTA = {k: "m" for k in ["ota", "cable"] + LIVE5}  # a team-market local station


def channel_avail(name):
    n = name.strip().upper()
    n = ALIASES.get(n, n)
    return CHANNELS.get(n)


def availability(rows):
    """rows = build.watch_rows(ev). Returns (yes_keys, maybe_keys, needs_check).
    "yes" only for national channels we know; local/regional/unknown rows only ever add "maybe"."""
    av, check = {}, False
    if not rows:
        return [], [k for k in ALL_KEYS if k in MAYBE_PAYTV], True
    for r in rows:
        if r["kind"] == "league-pass":
            continue
        m = channel_avail(r["name"]) if r["where"] in ("National", "Regional") else None
        if m is not None and r["where"] == "Regional":
            m = {k: "m" for k in m}
        if m is None:
            if r["kind"] == "ota":
                m = MAYBE_LOCAL_OTA
            elif r["kind"] == "team-app":
                m = {"prime-video": "m"} if "prime video" in r["name"].lower() else {}
            else:
                m = MAYBE_PAYTV
        if any(v == "m" for v in m.values()):
            check = True
        for k, v in m.items():
            if av.get(k) != "y":
                av[k] = v
    yes = [k for k in ALL_KEYS if av.get(k) == "y"]
    maybe = [k for k in ALL_KEYS if av.get(k) == "m"]
    return yes, maybe, check


def cbb_keep(ev):
    """Men's college hoops: keep Top 25 games and games on a national TV channel / major stream."""
    ranked = any(((ev.get(s) or {}).get("rank") or 99) <= 25 for s in ("home", "away"))
    nat = [channel_avail(n) for n in ev["broadcasts"]["national"]]
    big = any(m and any(v == "y" for k, v in m.items() if k not in ("espn-app",)) for m in nat)
    return ranked or big
