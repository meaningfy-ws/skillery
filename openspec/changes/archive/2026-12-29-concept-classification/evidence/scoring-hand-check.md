# The scoring, checked by hand

Worked out on paper by the lead of stage 3 on 2026-12-29, from D-6, D-7 and D-8 of `design.md`,
before `scoring.py` and `bands.py` existed. The tests take their expected numbers from here and never
from the code. Words: Y = yes 0.95, y = probably yes 0.75, n = probably no 0.25, N = no 0.05. All
trees are invented. A lead is `v / (v + u)`, `v` the value taken and `u` the best other one.

## H1. The example of D-6

Tree: Q1 Yes -> Q2, No -> C; Q2 Yes -> A, No -> B. Five runs alike: Q1 y, Q2 n.

- A = 0.75 x 0.25 = 0.1875; B = 0.75 x 0.75 = 0.5625; C = 0.25. Sum 1.
- Best B, runner-up A or C: C (0.25 > 0.1875). Their paths part at Q1.
- deciding = 0.75 / (0.75 + 0.25) = 0.75; weakest = min(0.75, 0.75) = 0.75; share = 1. **leaning**.

## H2. Paths of different length

A chain: q1 Yes -> q2, No -> Z; q2 Yes -> S, No -> q3; q3 Yes -> q4, No -> M; q4 Yes -> N, No -> q5;
q5 Yes -> F, No -> q6; q6 Yes -> P, No -> G. Every run alike, every answer towards G.

| Leaf | Steps | Answers "probably" (0.75) | Answers firm (0.95) |
|---|---|---|---|
| Z | 1 | 0.25 | 0.05 |
| S | 2 | 0.75 x 0.25 = 0.1875 | 0.95 x 0.05 = 0.0475 |
| M | 3 | 0.5625 x 0.25 = 0.140625 | 0.9025 x 0.05 = 0.045125 |
| N | 4 | 0.421875 x 0.25 = 0.10546875 | 0.857375 x 0.05 = 0.04286875 |
| F | 5 | 0.31640625 x 0.25 = 0.0791015625 | 0.81450625 x 0.05 = 0.0407253125 |
| P | 6 | 0.2373046875 x 0.25 = 0.059326171875 | 0.7737809375 x 0.05 = 0.038689046875 |
| G | 6 | 0.75^6 = 0.177978515625 | 0.95^6 = 0.735091890625 |
| Sum | | 1 | 1 |

- Firm: best G, runner-up Z, deciding 0.95, weakest 0.95, share 1. **firm**: six steps cost no doubt.
- "Probably": best **Z**, runner-up S, although every answer points to G, which comes third. The one
  step to Z was answered "probably no": deciding = weakest = 0.25 / (0.25 + 0.75) = 0.25. **weak**.

So the product can put a short path that the answers argue against above a long one that each of them
leans to. It takes six steps of "probably" here (0.178 < 0.25); with four it does not (0.75^4 = 0.316).
It is never hidden: the winner then has a step under 0.5, and the band is weak. In general, a result
that is not weak takes the best-valued option at every step of its path, because `weakest` >= 0.5
says exactly that. In D3 the two leaves for physical objects are six steps deep.

## H3. A question with several options

M: q1 a -> q2, b -> B, c -> C; q2 Yes -> A1, No -> A2. Five runs alike: q1 a y, b n, c N; q2 Y.

- Sum of the words at q1: 0.75 + 0.25 + 0.05 = 1.05; a = 15/21, b = 5/21, c = 1/21.
- A1 = 15/21 x 19/20 = 19/28 = 0.678571; A2 = 1/28 = 0.035714; B = 5/21 = 0.238095; C = 1/21 =
  0.047619. Sum 20/28 + 6/21 = 5/7 + 2/7 = 1.
- Best A1, runner-up B. deciding = 15/20 = 0.75; weakest = min(0.75, 0.95) = 0.75. **leaning**.

Eight options, one y and seven n: sum 2.5; 0.3 and seven times 0.1; lead 0.3 / 0.4 = 0.75. **leaning**,
as for two options. Three options, all Y: 1/3 each, the first in the file is best, lead 0.5. **weak**.

## H4. A way out of the framework

X: q1 Yes -> q2, No -> out; q2 Yes -> A, No -> B. Five runs alike: q1 n, q2 Y.

- A = 0.25 x 0.95 = 0.2375; B = 0.0125; the way out 0.75. Sum 1.
- Best A, runner-up B, `outside` set. deciding 0.95 (at q2), weakest 0.25 (at q1). **weak**.

The way out as the only reason for the doubt: q1 Yes -> q2, No -> out; q2 has eight options, each a
leaf. Three runs q1 Y, two N; every run q2 first option y, the others n.

- q1 Yes = (3 x 0.95 + 2 x 0.05) / 5 = 0.59; the way out 0.41. First leaf 0.59 x 0.3 = 0.177, the
  others 0.059 each. Sum 0.41 + 0.177 + 7 x 0.059 = 1.
- Best is the first leaf; deciding 0.75, weakest 0.59, share 1 (a run's own best category is never a
  way out). None of the three limits is broken, and `outside` alone makes it **weak**.

## H5. Runs that disagree

Tree of H1. Q2 Y in every run.

- Q1 three Y, two N: Q1 Yes = 0.59. A = 0.59 x 0.95 = 0.5605; B = 0.0295; C = 0.41. Best A, runner-up
  C, deciding 0.59, weakest 0.59, share 3/5. **weak**, by the deciding step.
- Q1 four Y, one N: Q1 Yes = 0.77. A = 0.7315; B = 0.0385; C = 0.23. deciding 0.77, weakest 0.77,
  share 4/5. **leaning**.
- Q1 four Y, one y: Q1 Yes = 0.91. deciding 0.91, weakest 0.91, share 1. **firm**.
- Q1 three Y, two y: 0.87. **leaning**.

No run chose the best category: Q1 Yes -> Q2, No -> Q3; Q2 Yes -> A, No -> B; Q3 Yes -> C, No -> D. Two
runs. Run 1: Q1 Y, Q2 n, Q3 N. Run 2: Q1 N, Q2 Y, Q3 Y.

- Run 1 alone: B = 0.95 x 0.75 = 0.7125 is best. Run 2 alone: C = 0.95 x 0.95 = 0.9025 is best.
- Averages: Q1 0.5, Q2 (0.25 + 0.95) / 2 = 0.6, Q3 0.5. A = 0.3, B = 0.2, C = 0.25, D = 0.25. Sum 1.
- Best A, runner-up C (level with D, first in the file). Parted at Q1: deciding 0.5, share 0. **weak**.
- The assumption is the reason of run 1 at Q1: it has the highest value for Yes there (0.95).

## H6. Missing answers

Tree of H1, five runs, Q1 Y in each; Q2 Y in four runs, missing in the third (neutral 0.5).

- Q2 Yes = (4 x 0.95 + 0.5) / 5 = 0.86. A = 0.95 x 0.86 = 0.817; B = 0.133; C = 0.05. Sum 1.
- Best A, runner-up B, deciding 0.86, weakest 0.86, share 1 (A and B are level in run 3, and A comes
  first). By its figures it would be leaning; the missing answer on the best path makes it **weak**.

Four-leaf tree of H5, Q1 Y and Q2 Y in every run, Q3 missing in every run: A = 0.9025, B = 0.0475,
C = D = 0.025. Q3 is not on the best path: **firm**, with Q3 listed as missing. For three options the
neutral value is 1/3 each.

## H7. The limits are met exactly

Tree of H1, Q2 Y. Two runs, Q1 Y and n: Q1 Yes = 0.6, deciding 0.6, which is not under 0.6. Run 2
alone: A = 0.2375, C = 0.75, so its best is C and share = 0.5: **weak**, by the share alone.
In the first case of H5 the share is 3/5 = 0.6, which is not under 0.6 either: that case is weak by its
deciding step only.
