"""Monte Carlo simulation of Brasileirao Serie A 2026, round 38 (2026-12-02, 21:30).

Each match score is drawn from two independent Poisson distributions. Rates come from
each team's goals for and against over rounds 1 to 37, scaled by the league average,
plus a home advantage factor. The final table is sorted by the CBF tiebreakers:
points, wins, goal difference, goals for. All 10 matches are simulated, not only the
4 relegation games, so no team's safety is assumed.

Run: python3 sim.py [n_sims]
"""
import math
import random
import sys
from collections import Counter

# Standings after round 37: team, points, wins, goals for, goals against.
# Source: sofutebol.com.br and valorfinal.com.br, read 2026-12-02 (both agree on every number).
TABLE = [
    ("Flamengo", 81, 24, 76, 33),
    ("Palmeiras", 74, 21, 64, 29),
    ("Cruzeiro", 69, 21, 60, 50),
    ("Fluminense", 63, 18, 57, 43),
    ("Athletico-PR", 57, 16, 56, 50),
    ("Bahia", 57, 15, 52, 47),
    ("Santos", 53, 14, 54, 53),
    ("Atletico-MG", 52, 14, 45, 43),
    ("Bragantino", 50, 14, 46, 42),
    ("Vasco", 50, 14, 49, 52),
    ("Sao Paulo", 48, 13, 43, 42),
    ("Coritiba", 46, 12, 43, 54),
    ("Vitoria", 44, 12, 44, 57),
    ("Corinthians", 44, 11, 44, 44),
    ("Mirassol", 44, 11, 42, 49),
    ("Botafogo", 43, 11, 48, 60),
    ("Internacional", 41, 10, 42, 49),
    ("Gremio", 41, 10, 41, 50),
    ("Remo", 32, 7, 42, 64),
    ("Chapecoense", 24, 5, 37, 74),
]
GAMES_PLAYED = 37

# Round 38, home team first.
FIXTURES = [
    ("Remo", "Corinthians"),
    ("Gremio", "Mirassol"),
    ("Santos", "Botafogo"),
    ("Cruzeiro", "Internacional"),
    ("Flamengo", "Chapecoense"),
    ("Vasco", "Vitoria"),
    ("Palmeiras", "Coritiba"),
    ("Bragantino", "Fluminense"),
    ("Athletico-PR", "Sao Paulo"),
    ("Bahia", "Atletico-MG"),
]
KEY_GAMES = 4  # the first 4 fixtures decide the two open relegation spots

HOME = 1.18  # home side scores ~1.4x the away side (1.18**2), the usual Brasileirao ratio
MAX_GOALS = 15  # 10 cut off 0.14% for Flamengo x Chapecoense; 15 is negligible everywhere

STATS = {t: (p, w, gf, ga) for t, p, w, gf, ga in TABLE}
AVG = sum(gf for _, _, _, gf, _ in TABLE) / (len(TABLE) * GAMES_PLAYED)  # goals per team per game


def rates(home, away):
    """Expected goals (home, away) from attack and defence strength relative to the league."""
    att = lambda t: STATS[t][2] / GAMES_PLAYED / AVG
    dfn = lambda t: STATS[t][3] / GAMES_PLAYED / AVG
    return AVG * att(home) * dfn(away) * HOME, AVG * att(away) * dfn(home) / HOME


def score_table(home, away):
    lh, la = rates(home, away)
    pois = lambda lam, k: math.exp(-lam) * lam**k / math.factorial(k)
    scores = [(h, a) for h in range(MAX_GOALS + 1) for a in range(MAX_GOALS + 1)]
    weights = [pois(lh, h) * pois(la, a) for h, a in scores]
    assert sum(weights) > 0.9999, (home, away, sum(weights))
    return scores, weights


def simulate(n, seed=2026):
    rng = random.Random(seed)  # fixed seed: the numbers in the post are reproducible
    draws = [rng.choices(*score_table(h, a), k=n) for h, a in FIXTURES]

    z4 = Counter()      # team -> times finishing 17th to 20th
    pairs = Counter()   # (17th, 18th) pair -> count
    cond = Counter()    # (team, own result) -> times relegated with that result
    seen = Counter()    # (team, own result) -> times that result happened
    exact_ties = Counter()  # (16th, 17th) pair equal on every tiebreaker we model

    for i in range(n):
        st = {t: list(v) for t, v in STATS.items()}
        result = {}
        for (home, away), d in zip(FIXTURES, draws):
            h, a = d[i]
            for t, gf, ga in ((home, h, a), (away, a, h)):
                s = st[t]
                s[2] += gf
                s[3] += ga
                if gf > ga:
                    s[0] += 3
                    s[1] += 1
                    result[t] = "win"
                elif gf == ga:
                    s[0] += 1
                    result[t] = "draw"
                else:
                    result[t] = "loss"

        key = {t: (p, w, gf - ga, gf) for t, (p, w, gf, ga) in st.items()}
        # Next CBF criterion is head-to-head, and it is level for every tie that can happen
        # at the line: Gremio-Mirassol (2-1 Mirassol away, so a one-goal Gremio win is the
        # only way they tie) and Gremio-Inter (0-0 and 1-1 in the league). After that come
        # red and yellow cards.
        # shortcut: cards are a coin flip, no reliable card totals found on 2026-12-02;
        # add them as a 5th key element if they turn up.
        order = sorted(st, key=lambda t: (key[t], rng.random()), reverse=True)
        if key[order[15]] == key[order[16]]:
            exact_ties[tuple(sorted(order[15:17]))] += 1

        bottom = order[16:]
        z4.update(bottom)
        pairs[tuple(sorted(order[16:18]))] += 1
        for t in st:
            seen[(t, result[t])] += 1
        for t in bottom:
            cond[(t, result[t])] += 1

    return z4, pairs, cond, seen, exact_ties


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
    z4, pairs, cond, seen, exact_ties = simulate(n)

    # Remo and Chapecoense are mathematically relegated: a model that disagrees is broken.
    assert z4["Remo"] == n and z4["Chapecoense"] == n, z4
    assert sum(z4.values()) == 4 * n

    pct = lambda x, total=n: 100 * x / total if total else 0.0
    print(f"Brasileirao 2026, round 38: {n:,} simulations (league avg {AVG:.2f} goals per team per game)\n")

    print("Model odds for the relegation games (home win / draw / away win, expected goals):")
    for home, away in FIXTURES[:KEY_GAMES]:
        scores, weights = score_table(home, away)
        hw = sum(p for (h, a), p in zip(scores, weights) if h > a)
        dr = sum(p for (h, a), p in zip(scores, weights) if h == a)
        lh, la = rates(home, away)
        print(f"  {home:>13} x {away:<13} {100*hw:5.1f}% / {100*dr:5.1f}% / {100*(1-hw-dr):5.1f}%"
              f"   xG {lh:.2f} x {la:.2f}")

    print("\nRelegation probability (17th to 20th), and given the team's own result:")
    print(f"  {'team':<14}{'relegated':>10}{'if win':>10}{'if draw':>10}{'if loss':>10}")
    for team, c in z4.most_common():
        cells = "".join(f"{pct(cond[(team, r)], seen[(team, r)]):9.1f}%" for r in ("win", "draw", "loss"))
        print(f"  {team:<14}{pct(c):9.1f}%{cells}")
    for team in STATS:
        if team not in z4:
            print(f"  {team:<14}{0:9.1f}%")

    print("\nMost likely pair to join Remo and Chapecoense:")
    for (a, b), c in pairs.most_common(6):
        print(f"  {a} + {b}: {pct(c):.1f}%")

    print("\nSimulations where 16th and 17th tie on points, wins, GD, goals for and head-to-head")
    print("(decided by cards, simulated as a coin flip, so each team's number above can move by half of this):")
    for (a, b), c in exact_ties.most_common():
        print(f"  {a} x {b}: {pct(c):.2f}%")


if __name__ == "__main__":
    main()
