# Method

## Question

What set Leicester apart in 2015/16, and how do you prepare to play against them?

## Data

StatsBomb Open Data, Premier League 2015/16: 380 matches, 1,313,773 events, including 38 Leicester matches.
Goals counted from the events (own goals included) match the final score in all 380 matches.

Coordinates: the pitch is 120 × 80, always from the point of view of the team performing the event. Every team
attacks towards x = 120, and y = 0 is the attacking team's left side.

## Comparison with the league

The league average is the plain mean of the 20 team results. Rank 1 means the highest value, except for measures
where lower means better or more intense: time to shot, PPDA, goals conceded and xG conceded.
All thresholds are in `src/config.py`.

## Definitions of the measures

**Spell on the ball.** Consecutive actions of one team until the opponent plays the ball (a pass, carry, successful
dribble, shot, clearance or their own recovery), the half ends or play restarts from a set piece. A block,
a goalkeeper's save or a failed recovery attempt by the opponent does not end the spell.

**Ball recovery.** The first action of a spell, if it is one of:
- a successful Ball Recovery (without `recovery_failure`),
- a won Interception (Won, Success In Play, Success Out),
- a won tackle (Duel of type Tackle: Won, Success In Play, Success Out),
- an accurate first-touch pass marked as Recovery or Interception.

The same spell must contain at least one action that shows control: a pass, carry, dribble or shot.
One spell counts as one recovery at most.

**Shot within 15 s of a recovery.** The share of recoveries followed by a shot in the same spell within 15 s.

**Goals within 15 s of a recovery.** The number of goals from such attacks out of all the team's goals in the
season, including penalties, set pieces and opponents' own goals. For Leicester it is 30 of 68.

**Time from recovery to shot.** The median number of seconds to the first shot of the spell, with no time limit.

**Dangerous attack after a recovery.** A shot, or an accurate pass or carry from outside into the box, within 15 s.
Zones: a 6 × 3 grid, with fewer than 40 recoveries marked as a small sample.

**Counter-attacks.** Possessions marked by StatsBomb as From Counter. The xG share excludes penalties.

**PPDA.** Opponent passes in their own 60% of the pitch (x ≤ 72) divided by the team's defensive actions in the
same area (their x ≥ 48): tackles won and lost, interceptions, times dribbled past (Dribbled Past) and fouls,
without offensive fouls. Lower means more intense pressing.

**Where goals came from.** In this order: own goals, penalties, corners and free kicks (From Corner, From Free Kick),
counters, open play.

**Player chains.** Consecutive players on the ball from the recovery to the last shot within the 15 s window.

**Players.** Values per 90 minutes. Minutes are counted on a 90-minute scale, without added time. The percentile is
calculated among players from the same position group with at least 900 minutes. The position is the one the player
spent the most time in. A player who changed clubs during the season is counted separately for each club.

## What changed after looking at the data

1. **The StatsBomb possession number was replaced with a custom spell.** The number sometimes stays the same after
   the ball is lost. In match 3754290 Kanté intercepted the ball, carried it and beat an opponent, while the
   possession was still assigned to City.
2. **Accurate first-touch passes were added to recoveries.** StatsBomb does not record them as Ball Recovery.
   They are 22,434 of the 61,200 recoveries in the league (37%), so leaving them out would understate the number.
3. **Minutes were corrected for red cards and substitutions.** In the line-ups, players who were sent off have
   playing time until the end of the match, and a few substituted players return to the pitch.

## Does the main finding depend on the definition?

Leicester's league rank and result (league average in brackets):

| Window | Full definition | Without first-touch passes |
|---|---|---|
| 10 s | 2nd, 5.9% (4.7%) | 2nd, 7.0% (5.8%) |
| 15 s | 2nd, 7.7% (6.2%) | 2nd, 8.9% (7.3%) |
| 20 s | 3rd, 8.6% (7.2%) | 3rd, 9.9% (8.3%) |

The finding is the same in every variant.

The finding about dangerous attacks after a recovery in their own third is weaker, but still above average:

| Window | Leicester | League average | Rank |
|---|---|---|---|
| 10 s | 2.7% | 1.7% | 2nd |
| 15 s | 5.6% | 3.8% | 2nd |
| 20 s | 6.4% | 5.0% | 4th |

## Manual check

Match 3754290, Manchester City 1:3 Leicester. Sequences read from the raw events:

| Recovery | Sequence | Time to shot |
|---|---|---|
| Fuchs, tackle, 1st half 35:00 | Fuchs → Drinkwater → Mahrez → Drinkwater → Albrighton, shot | 11.9 s |
| Simpson, first-touch pass, 2nd half 21:46 | Simpson → Drinkwater → Vardy, shot | 8.9 s |
| Simpson, interception, 2nd half 34:55 | Simpson → Kanté → Albrighton → Vardy, shot | 14.2 s |

The first sequence contains two recovery events (the tackle by Fuchs and a ball recovery by Drinkwater).
The measure counts them as one recovery.

## Limitations

- One season and one top European league. The results should not be carried over to other competitions.
- No data on movement off the ball: we do not know how players were positioned or how much they ran.
- Home and away are 19 matches each, and a single match is a very small sample. Differences were not tested
  statistically.
- The data describes what happened, not why. The number of crosses allowed does not tell us whether it was
  a deliberate choice.
- Corners and free kicks cover the whole possession after the set piece, even if the shot came later.
- Counter-attacks rely on the StatsBomb label, which cannot be reproduced from coordinates alone.
