# Brasileirão 2026: who goes down on the last day?

Monte Carlo simulation of the final round of Brazil's Série A 2026 (round 38, 2 December 2026),
estimating each club's chance of relegation. Remo and Chapecoense were already down, so five
clubs were fighting over the last two spots.

LinkedIn post (PT-BR): https://lnkd.in/p/degcMffS

![Relegation chance per club](chart.png)

## Run

```sh
python3 sim.py            # 100,000 runs, about 2 s
python3 sim.py 1000000    # 1,000,000 runs, about 18 s
```

Python 3, standard library only. The seed is fixed (2026), so every run prints the same numbers.

## Model

1. **Strength.** Each club gets an attack rating (goals scored per game ÷ league average) and a
   defence rating (goals conceded per game ÷ league average), from rounds 1 to 37. The league
   average is 1.33 goals per team per game.
2. **Expected goals.** Home side: average × home attack × away defence × 1.18. Away side:
   average × away attack × home defence ÷ 1.18. The 1.18 factor makes home teams score about 1.4x
   what away teams do, the usual ratio in the Brasileirão.
3. **Scorelines.** Two independent Poisson distributions turn expected goals into the probability
   of every score. Cruzeiro x Internacional, for example, comes out 59% / 22% / 19%.
4. **Simulation.** Each run draws a score for all 10 matches, updates the table and sorts it by the
   CBF tiebreakers: points, wins, goal difference, goals for. Head-to-head is level for every tie
   that can happen at the line, so the next criterion (cards) decides. No reliable card totals
   were found, so that step is a coin flip, and the output reports how often it happens.

## Results (1,000,000 runs, `results-1m.txt`)

| Club | Relegated | Runs | If win | If draw | If loss |
|---|---|---|---|---|---|
| Internacional | 83.4% | 834,198 | 12.6% | 100% | 100% |
| Grêmio | 61.4% | 614,328 | 12.2% | 100% | 100% |
| Botafogo | 43.1% | 430,823 | 0.0% | 54.3% | 54.5% |
| Mirassol | 12.1% | 120,567 | 0.0% | 0.0% | 27.4% |
| Corinthians | 0.008% | 84 | | | |

- Most likely pair to go down: Grêmio and Internacional, 49.7%.
- In 7.59% of runs Grêmio beats Mirassol by exactly one goal. Mirassol won the first leg 2-1, so
  the two finish level on every criterion up to cards.
- 100,000 and 1,000,000 runs differ by at most 0.1 point on any figure.
- An independent 1M-run model from valorfinal.com.br gave Internacional 84.9%, Grêmio 63.9%,
  Botafogo 39.2% and Mirassol 12.0%.

## What it ignores

- Recent form, injuries and motivation (Remo already relegated, Cruzeiro locked in 3rd).
- Club-specific home advantage: one factor for everyone.
- Independent Poisson slightly underestimates draws.
- The card tiebreaker, replaced by a coin flip.

## Outcome

To be filled in after the round.

## Data

- Standings after round 37: [sofutebol.com.br](https://www.sofutebol.com.br/classificacao-brasileirao)
  and [valorfinal.com.br](https://valorfinal.com.br/tabela-brasileirao-serie-a), read 2 December 2026.
  Both agree on every number. Not checked against the CBF site.
- Tiebreak rules (REC Série A 2026, Art. 15), as quoted by
  [NETVASCO](https://www.netvasco.com.br/n/391834/cbf-tira-a-tabela-de-classificacao-do-brasileiro-do-ar-e-retorna-com-o-vasco-no-z4)
  and [Trivela](https://trivela.com.br/brasil/campeonato-brasileiro/brasileirao-criterios-desempate/).
- Head-to-head: Mirassol 2-1 Grêmio (round 19), Grenais 0-0 and 1-1.

## Files

| File | What it is |
|---|---|
| `sim.py` | The simulation |
| `results.txt`, `results-1m.txt` | Output of 100,000 and 1,000,000 runs |
| `chart.html`, `chart.png` | Chart for the post; the PNG is a 2x screenshot of the HTML at 600x600 |
