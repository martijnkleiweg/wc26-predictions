from app import db
from datetime import datetime


class Team(db.Model):
    __tablename__ = "teams"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    code = db.Column(db.String(3), unique=True, nullable=False)  # ISO 3166-1 alpha-3
    group_letter = db.Column(db.String(1), nullable=False)
    elo_rating = db.Column(db.Float, default=1500.0)
    fifa_ranking = db.Column(db.Integer)
    confederation = db.Column(db.String(16))  # UEFA, CONMEBOL, etc.
    flag_url = db.Column(db.String(256))

    def __repr__(self):
        return f"<Team {self.name} ({self.code}) ELO={self.elo_rating:.0f}>"


class Match(db.Model):
    __tablename__ = "matches"

    id = db.Column(db.Integer, primary_key=True)
    group_letter = db.Column(db.String(1), nullable=False)
    matchday = db.Column(db.Integer, nullable=False)  # 1, 2, or 3
    home_team_id = db.Column(db.Integer, db.ForeignKey("teams.id"), nullable=False)
    away_team_id = db.Column(db.Integer, db.ForeignKey("teams.id"), nullable=False)
    kickoff = db.Column(db.DateTime)
    venue = db.Column(db.String(128))
    city = db.Column(db.String(64))
    slug = db.Column(db.String(128), unique=True, nullable=False)  # e.g. "usa-vs-mexico"

    # Predictions (pre-computed from ELO)
    home_win_prob = db.Column(db.Float)
    draw_prob = db.Column(db.Float)
    away_win_prob = db.Column(db.Float)

    # Results (filled in during tournament)
    home_goals = db.Column(db.Integer)
    away_goals = db.Column(db.Integer)
    status = db.Column(db.String(16), default="scheduled")  # scheduled, live, finished

    home_team = db.relationship("Team", foreign_keys=[home_team_id])
    away_team = db.relationship("Team", foreign_keys=[away_team_id])

    def __repr__(self):
        return f"<Match {self.slug}>"


class OddsSnapshot(db.Model):
    """Track odds over time for each match from various bookmakers."""

    __tablename__ = "odds_snapshots"

    id = db.Column(db.Integer, primary_key=True)
    match_id = db.Column(db.Integer, db.ForeignKey("matches.id"), nullable=False)
    bookmaker = db.Column(db.String(32), nullable=False)  # draftkings, fanduel, etc.
    home_odds = db.Column(db.Float)  # American odds
    draw_odds = db.Column(db.Float)
    away_odds = db.Column(db.Float)
    fetched_at = db.Column(db.DateTime, default=datetime.utcnow)

    match = db.relationship("Match", backref="odds_history")
