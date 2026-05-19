import json
import os
from flask import Blueprint, render_template, current_app, abort, jsonify

from app.elo import match_probabilities, ELO_RATINGS, HOST_NATIONS
from app.simulator import simulate_group

bp = Blueprint("main", __name__)

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


def load_groups():
    with open(os.path.join(DATA_DIR, "groups.json")) as f:
        return json.load(f)


@bp.route("/")
def index():
    groups = load_groups()
    # Pre-compute group favorites
    group_summaries = {}
    for letter, data in sorted(groups.items()):
        teams = data["teams"]
        rated = sorted(teams, key=lambda t: ELO_RATINGS.get(t, 1500), reverse=True)
        group_summaries[letter] = {
            "teams": teams,
            "favorite": rated[0],
            "favorite_elo": ELO_RATINGS.get(rated[0], 1500),
        }
    return render_template(
        "index.html",
        groups=group_summaries,
        elo_ratings=ELO_RATINGS,
        affiliate_dk=current_app.config["DRAFTKINGS_AFFILIATE_URL"],
        affiliate_fd=current_app.config["FANDUEL_AFFILIATE_URL"],
    )


@bp.route("/group/<letter>")
def group_page(letter):
    letter = letter.upper()
    groups = load_groups()
    if letter not in groups:
        abort(404)

    data = groups[letter]
    teams = data["teams"]

    # Generate all match pairings with probabilities
    matches = []
    for i in range(len(teams)):
        for j in range(i + 1, len(teams)):
            home, away = teams[i], teams[j]
            probs = match_probabilities(
                ELO_RATINGS.get(home, 1500),
                ELO_RATINGS.get(away, 1500),
                home_is_host=home in HOST_NATIONS,
                away_is_host=away in HOST_NATIONS,
            )
            slug = f"{home.lower().replace(' ', '-')}-vs-{away.lower().replace(' ', '-')}"
            matches.append({
                "home": home,
                "away": away,
                "home_elo": ELO_RATINGS.get(home, 1500),
                "away_elo": ELO_RATINGS.get(away, 1500),
                "probs": probs,
                "slug": slug,
            })

    # Run simulation
    sim_results = simulate_group(teams, n_sims=10000)

    # Sort teams by advancement probability
    standings = sorted(
        teams,
        key=lambda t: sim_results[t]["advance_pct"],
        reverse=True,
    )

    return render_template(
        "group.html",
        letter=letter,
        teams=teams,
        matches=matches,
        sim_results=sim_results,
        standings=standings,
        elo_ratings=ELO_RATINGS,
        affiliate_dk=current_app.config["DRAFTKINGS_AFFILIATE_URL"],
        affiliate_fd=current_app.config["FANDUEL_AFFILIATE_URL"],
    )


@bp.route("/match/<slug>")
def match_page(slug):
    # Parse team names from slug
    parts = slug.split("-vs-")
    if len(parts) != 2:
        abort(404)

    # Find teams (handle multi-word names)
    groups = load_groups()
    all_teams = set()
    for data in groups.values():
        all_teams.update(data["teams"])

    home_slug, away_slug = parts
    home = next((t for t in all_teams if t.lower().replace(" ", "-") == home_slug), None)
    away = next((t for t in all_teams if t.lower().replace(" ", "-") == away_slug), None)

    if not home or not away:
        abort(404)

    probs = match_probabilities(
        ELO_RATINGS.get(home, 1500),
        ELO_RATINGS.get(away, 1500),
        home_is_host=home in HOST_NATIONS,
        away_is_host=away in HOST_NATIONS,
    )

    # Find which group this match belongs to
    group_letter = None
    for letter, data in groups.items():
        if home in data["teams"] and away in data["teams"]:
            group_letter = letter
            break

    return render_template(
        "match.html",
        home=home,
        away=away,
        home_elo=ELO_RATINGS.get(home, 1500),
        away_elo=ELO_RATINGS.get(away, 1500),
        probs=probs,
        group_letter=group_letter,
        slug=slug,
        affiliate_dk=current_app.config["DRAFTKINGS_AFFILIATE_URL"],
        affiliate_fd=current_app.config["FANDUEL_AFFILIATE_URL"],
    )


@bp.route("/api/simulate/<letter>")
def api_simulate(letter):
    """API endpoint for client-side simulator."""
    letter = letter.upper()
    groups = load_groups()
    if letter not in groups:
        return jsonify({"error": "Invalid group"}), 404

    results = simulate_group(groups[letter]["teams"], n_sims=10000)
    return jsonify(results)


@bp.route("/simulator")
def simulator_page():
    groups = load_groups()
    return render_template(
        "simulator.html",
        groups=groups,
        elo_ratings=ELO_RATINGS,
    )
