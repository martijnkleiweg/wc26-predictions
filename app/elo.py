"""
ELO-based win probability calculator for World Cup matches.

Uses the standard ELO expected score formula with adjustments for:
- Home advantage (host country gets a boost)
- Tournament context (knockout vs group stage)
- Draw probability (soccer-specific: ~25% base rate)

ELO ratings sourced from worldfootballrankings.com / eloratings.net (April 2026)
"""

import math

K_FACTOR = 60
HOME_ADVANTAGE = 100
DRAW_FACTOR = 0.36


def expected_score(elo_a: float, elo_b: float) -> float:
    return 1 / (1 + 10 ** ((elo_b - elo_a) / 400))


def match_probabilities(
    home_elo: float,
    away_elo: float,
    home_is_host: bool = False,
    away_is_host: bool = False,
    neutral: bool = True,
) -> dict:
    adj_home = home_elo
    adj_away = away_elo

    if not neutral:
        adj_home += HOME_ADVANTAGE
    if home_is_host:
        adj_home += HOME_ADVANTAGE * 0.5
    if away_is_host:
        adj_away += HOME_ADVANTAGE * 0.5

    exp_home = expected_score(adj_home, adj_away)
    exp_away = 1 - exp_home

    closeness = 1 - abs(exp_home - exp_away)
    draw_prob = DRAW_FACTOR * closeness
    remaining = 1 - draw_prob
    home_win = exp_home * remaining
    away_win = exp_away * remaining

    return {
        "home_win": round(home_win, 4),
        "draw": round(draw_prob, 4),
        "away_win": round(away_win, 4),
    }


def update_elo(
    winner_elo: float, loser_elo: float, draw: bool = False, k: float = K_FACTOR
) -> tuple[float, float]:
    exp_w = expected_score(winner_elo, loser_elo)
    exp_l = 1 - exp_w
    if draw:
        new_a = winner_elo + k * (0.5 - exp_w)
        new_b = loser_elo + k * (0.5 - exp_l)
    else:
        new_a = winner_elo + k * (1 - exp_w)
        new_b = loser_elo + k * (0 - exp_l)
    return round(new_a, 1), round(new_b, 1)


# ELO ratings for all 48 WC 2026 teams
# Sources: FIFA/Coca-Cola rankings (April 1, 2026) + worldfootballrankings.com
# Using FIFA points as ELO proxy (the FIFA system IS Elo-based since 2018)
ELO_RATINGS = {
    # Pot 1 (hosts + top 9)
    "France": 1901,
    "Spain": 1876,
    "Argentina": 1875,
    "England": 1826,
    "Portugal": 1764,
    "Brazil": 1761,
    "Netherlands": 1758,
    "Morocco": 1756,
    "Belgium": 1740,
    "Mexico": 1658,
    "United States": 1645,
    "Canada": 1592,
    # Pot 2
    "Colombia": 1727,
    "Germany": 1717,
    "Japan": 1711,
    "Uruguay": 1695,
    "Croatia": 1692,
    "Senegal": 1665,
    "Ecuador": 1655,
    "Switzerland": 1648,
    "South Korea": 1638,
    "Egypt": 1634,
    "Austria": 1620,
    "Türkiye": 1618,
    # Pot 3
    "Australia": 1589,
    "Paraguay": 1583,
    "Norway": 1575,
    "Algeria": 1568,
    "Ivory Coast": 1559,
    "Iran": 1558,
    "Scotland": 1547,
    "Saudi Arabia": 1543,
    "Sweden": 1540,
    "Tunisia": 1527,
    "Panama": 1511,
    "Qatar": 1504,
    # Pot 4 (playoffs + lowest ranked)
    "South Africa": 1487,
    "Ghana": 1474,
    "DR Congo": 1464,
    "Iraq": 1460,
    "Uzbekistan": 1449,
    "Czechia": 1446,
    "Bosnia and Herzegovina": 1430,
    "New Zealand": 1397,
    "Jordan": 1390,
    "Haiti": 1371,
    "Cape Verde": 1355,
    "Curaçao": 1330,
}

HOST_NATIONS = {"United States", "Mexico", "Canada"}
