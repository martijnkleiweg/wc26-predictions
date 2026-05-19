# WC26 Predictions — World Cup 2026 Data-Driven Betting Insights

A Flask-based World Cup 2026 predictions site with ELO ratings, group stage simulations,
and sportsbook affiliate monetization.

## Revenue Model
- **CPA (Cost Per Acquisition)**: $100–$300 per new depositing customer via DraftKings/FanDuel
- **RevShare**: 25–35% of net gaming revenue for up to 730 days (FanDuel)
- **Target**: 10–50 signups during tournament = $1,000–$15,000

## Tech Stack
- **Backend**: Python 3.11+ / Flask
- **Database**: PostgreSQL (teams, matches, ELO, odds, results)
- **Frontend**: Jinja2 templates + vanilla JS (Chart.js for visualizations)
- **Deployment**: Railway / Render / DigitalOcean (cheap, fast)
- **Data sources**: Wikipedia (historical ELO), The Odds API (live odds), FIFA rankings

## Project Structure
```
wc26-predictions/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── config.py            # Config (DB, API keys, affiliate IDs)
│   ├── models.py            # SQLAlchemy models
│   ├── routes.py            # Route handlers
│   ├── elo.py               # ELO rating calculations
│   └── simulator.py         # Monte Carlo group stage simulator
├── templates/
│   ├── base.html            # Base template with SEO meta, nav, footer
│   ├── index.html           # Homepage: tournament overview
│   ├── group.html           # Group page: /group/<letter>
│   ├── match.html           # Match preview: /match/<slug>
│   ├── simulator.html       # Interactive group simulator
│   └── partials/
│       ├── affiliate_cta.html   # Reusable affiliate CTA block
│       └── match_card.html      # Match preview card
├── static/
│   ├── css/style.css
│   ├── js/simulator.js
│   └── img/flags/           # Country flag SVGs
├── data/
│   ├── groups.json          # Official WC2026 group draw
│   ├── elo_ratings.json     # Pre-computed ELO ratings
│   └── schedule.json        # Full match schedule
├── scripts/
│   ├── seed_db.py           # Seed database from JSON files
│   ├── update_odds.py       # Fetch latest odds from API
│   └── compute_elo.py       # Compute/update ELO ratings
├── requirements.txt
└── README.md
```

## Phased Rollout

### Phase 1 — Launch by June 8 (MVP)
- [ ] Flask app with group pages for all 12 groups (48 teams)
- [ ] ELO-based win probabilities for every group stage match
- [ ] Affiliate CTAs (DraftKings, FanDuel) on every match page
- [ ] SEO: meta tags, Open Graph, structured data
- [ ] Deploy to production

### Phase 2 — June 11 (Kickoff Day)
- [ ] Interactive Monte Carlo group stage simulator
- [ ] Knockout bracket predictor
- [ ] Live odds integration (The Odds API)
- [ ] Shareable results ("My bracket" social cards)

### Phase 3 — During Tournament
- [ ] Daily match previews with data-driven picks
- [ ] Auto-updating results and standings
- [ ] Email newsletter capture
- [ ] Twitter/X social card generation (OG images)

## Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://user:pass@localhost/wc26"
export ODDS_API_KEY="your_key_here"
export DRAFTKINGS_AFFILIATE_ID="your_id_here"
export FANDUEL_AFFILIATE_ID="your_id_here"

# Seed database
python scripts/seed_db.py

# Run dev server
flask run --debug
```

## Affiliate Program Applications
Apply NOW (3–7 day approval):
1. **DraftKings**: https://draftkings.com/affiliates (via Income Access)
2. **FanDuel**: https://www.fanduel.com/affiliates
3. **BetMGM**: https://partners.betmgm.com

## SEO Target Keywords
- "world cup 2026 predictions"
- "usa vs [team] prediction"
- "world cup group [X] predictions"
- "world cup 2026 best bets"
- "world cup 2026 odds"
- "[team] vs [team] world cup prediction"
