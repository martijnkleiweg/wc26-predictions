"""
Monte Carlo simulator for World Cup group stages.

Runs N simulations of all group stage matches using ELO-derived probabilities,
returning advancement probabilities for each team.
"""

import random
from collections import defaultdict
from app.elo import match_probabilities, ELO_RATINGS, HOST_NATIONS


def simulate_match(home_elo: float, away_elo: float, home_team: str, away_team: str) -> tuple[int, int]:
    """Simulate a single match, returning (home_goals, away_goals)."""
    probs = match_probabilities(
        home_elo,
        away_elo,
        home_is_host=home_team in HOST_NATIONS,
        away_is_host=away_team in HOST_NATIONS,
    )

    r = random.random()
    if r < probs["home_win"]:
        # Home win: generate plausible scoreline
        home_goals = random.choices([1, 2, 3, 4], weights=[35, 40, 18, 7])[0]
        away_goals = random.choices(
            range(home_goals), weights=[1] * home_goals
        )[0] if home_goals > 0 else 0
    elif r < probs["home_win"] + probs["draw"]:
        # Draw
        goals = random.choices([0, 1, 2, 3], weights=[30, 40, 22, 8])[0]
        home_goals = away_goals = goals
    else:
        # Away win
        away_goals = random.choices([1, 2, 3, 4], weights=[35, 40, 18, 7])[0]
        home_goals = random.choices(
            range(away_goals), weights=[1] * away_goals
        )[0] if away_goals > 0 else 0

    return home_goals, away_goals


def simulate_group(teams: list[str], n_sims: int = 10000) -> dict:
    """
    Simulate a group N times and return advancement probabilities.

    In 2026 format: top 2 advance automatically, 3rd place may advance
    (8 best 3rd-place teams from 12 groups advance).

    Returns dict mapping team -> {
        "advance_pct": float,  # P(finish 1st or 2nd)
        "win_group_pct": float,
        "third_place_pct": float,
        "avg_points": float,
        "avg_gd": float,
    }
    """
    stats = {t: defaultdict(float) for t in teams}
    position_counts = {t: defaultdict(int) for t in teams}

    # Generate all group match pairings (round-robin)
    matches = []
    for i in range(len(teams)):
        for j in range(i + 1, len(teams)):
            matches.append((teams[i], teams[j]))

    for _ in range(n_sims):
        # Track points, goal difference, goals for
        points = {t: 0 for t in teams}
        gd = {t: 0 for t in teams}
        gf = {t: 0 for t in teams}

        for home, away in matches:
            home_elo = ELO_RATINGS.get(home, 1500)
            away_elo = ELO_RATINGS.get(away, 1500)
            hg, ag = simulate_match(home_elo, away_elo, home, away)

            gf[home] += hg
            gf[away] += ag
            gd[home] += hg - ag
            gd[away] += ag - hg

            if hg > ag:
                points[home] += 3
            elif hg == ag:
                points[home] += 1
                points[away] += 1
            else:
                points[away] += 3

        # Sort by points, then GD, then GF
        standings = sorted(
            teams,
            key=lambda t: (points[t], gd[t], gf[t]),
            reverse=True,
        )

        for pos, team in enumerate(standings):
            position_counts[team][pos + 1] += 1
            stats[team]["total_points"] += points[team]
            stats[team]["total_gd"] += gd[team]

    # Compute final percentages
    results = {}
    for team in teams:
        first = position_counts[team].get(1, 0)
        second = position_counts[team].get(2, 0)
        third = position_counts[team].get(3, 0)

        results[team] = {
            "win_group_pct": round(first / n_sims * 100, 1),
            "advance_pct": round((first + second) / n_sims * 100, 1),
            "third_place_pct": round(third / n_sims * 100, 1),
            "avg_points": round(stats[team]["total_points"] / n_sims, 1),
            "avg_gd": round(stats[team]["total_gd"] / n_sims, 1),
        }

    return results
