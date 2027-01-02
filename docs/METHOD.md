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
where lower means better, quicker or more intense: time to shot, time on the ball, PPDA, goals conceded and xG
conceded.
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

**Ball possession.** The team's passes divided by the passes of both teams in its matches, over the whole season.
All passes count, also inaccurate ones and those from set pieces. Leicester made 15,093 of 35,551 passes (42.5%,
18th). Time on the ball, measured with the spells described above, gives 43.3% and the same rank. The Premier League
[reports 42.43%](https://www.premierleague.com/en/news/2748139).

**Forward speed.** Metres gained towards the goal divided by the seconds the moves took, on accurate passes and
carries together. Metres are the change of x on a pitch 105 m long, so a move backwards takes metres away. Set pieces
(corners, free kicks, throw-ins, goal kicks, kick-offs), moves without a duration and goalkeepers are left out.
The sum of metres is divided by the sum of seconds, so a long pass weighs more than a short one. With inaccurate passes
included Leicester are 2nd (2.84 m/s, average 2.42). On the map a move belongs to the zone where it started.

**Time on the ball.** The median number of seconds from receiving a pass to the first thing that ends the contact: the
same player's pass, shot, miscontrol, failed dribble, loss of the ball to an opponent or foul won. Carries and
successful dribbles do not end it. Receptions followed by an action of someone else, or by the end of the half,
are left out, and so are goalkeepers. That leaves 272,875 receptions in the league and 9,929 for Leicester.

**Ball kept under pressure.** The share of those receptions that ended in an accurate pass, a shot or a foul won, when
StatsBomb marked the reception as under pressure (1,250 for Leicester). Passes with an unknown outcome or stopped
for an injury are not counted. The same share is calculated for receptions without pressure.

**Counter-attacks.** Possessions marked by StatsBomb as From Counter. The xG share excludes penalties.

**PPDA.** Opponent passes in their own 60% of the pitch (x ≤ 72) divided by the team's defensive actions in the
same area (their x ≥ 48): tackles won and lost, interceptions, times dribbled past (Dribbled Past) and fouls,
without offensive fouls. Lower means more intense pressing.

**Own xG without penalties.** The sum of xG from all the team's shots except penalty kicks. Leicester took 13
penalties worth 10.2 xG: with them they are 1st in the league (66.3), without them 5th (56.1).

**Where goals came from.** In this order: own goals, penalties, corners and free kicks (From Corner, From Free Kick),
counters, open play.

**Player chains.** Consecutive players on the ball from the recovery to the last shot within the 15 s window.

**Players.** Values per 90 minutes. Minutes are counted on a 90-minute scale, without added time. The percentile is
calculated among players from the same position group with at least 900 minutes. The position is the one the player
spent the most time in. A player who changed clubs during the season is counted separately for each club.

**Danger added by passes and carries (xT).** xT (expected threat) is the chance that a team with the ball in
a given part of the pitch goes on to score. It is calculated on all 20 teams, on a 12 × 8 grid:
- Moves are carries and passes from play, without corners, free kicks, throw-ins, goal kicks and kick-offs.
  Shots are open-play shots only.
- Value of a zone = probability of a shot × mean xG of a shot + the sum of (probability of an accurate move to
  each zone × value of that zone). A failed move is worth 0 but stays in the denominator.
- The values depend on each other, so they are recalculated until no zone changes by more than 0.000001
  (at most 100 steps, 52 were needed). The counts are in SQL, the repetition is in `src/threat.py`.
- A player gets the value of the end zone minus the value of the start zone for every accurate move, per
  90 minutes. Moves backwards take value away.

| Player | xT per 90 | League rank in his position |
|---|---|---|
| Mahrez | 0.25 | 7th of 63 wingers |
| Vardy | 0.15 | 1st of 36 forwards |
| Kanté | 0.09 | 27th of 69 central midfielders |

The highest values in the league belong to Deulofeu (0.37), Montero (0.32) and Özil (0.31).

## What changed after looking at the data

1. **The StatsBomb possession number was replaced with a custom spell.** The number sometimes stays the same after
   the ball is lost. In match 3754290 Kanté intercepted the ball, carried it and beat an opponent, while the
   possession was still assigned to City.
2. **Accurate first-touch passes were added to recoveries.** StatsBomb does not record them as Ball Recovery.
   They are 22,434 of the 61,200 recoveries in the league (37%), so leaving them out would understate the number.
3. **Minutes were corrected for red cards and substitutions.** In the line-ups, players who were sent off have
   playing time until the end of the match, and a few substituted players return to the pitch.

4. **Passes per minute of possession were rejected as a measure of tempo.** Leicester's rank jumped with the shortest
   spell that counts, so the number says more about the limit than about the team:

| Spells counted | Leicester | League average | Rank |
|---|---|---|---|
| At least 2 passes | 23.7 | 22.2 | 1st |
| At least 5 passes | 22.1 | 21.1 | 1st |
| At least 2 s | 21.2 | 20.9 | 7th |
| At least 5 s | 19.4 | 19.7 | 14th |
| At least 10 s | 17.9 | 18.9 | 18th |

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
- xT sees only where the ball started and ended. It ignores pressure, the positions of defenders and dribbles, and
  a player is not charged for a failed pass. It rewards wingers and playmakers and says nothing about winning the
  ball, which is why Kanté is only average here.
- The value of an xT zone is the same for every team, so it does not show that a counter-attack from a given
  place is more dangerous than an attack against a set defence.
- Faster does not mean better. Teams with less of the ball usually move it forward faster: across the 20 teams the
  correlation between possession and forward speed is -0.54.
- Forward speed is mainly Leicester's away game: 6th at home and 1st away. Away they were also last at keeping the
  ball under pressure.
- Time on the ball is the time used, not the time the opponent allowed. A short one may be a choice or a necessity.
- Forwards often play first time, so time on the ball should be compared within a position. Each of the ten players on
  the chart has only 61 to 180 receptions under pressure, so gaps of a few percentage points may be down to chance.
- Counter-attacks rely on the StatsBomb label, which cannot be reproduced from coordinates alone.
