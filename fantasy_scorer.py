# maximum balls ever faced = 201
# maximum runs scores = 264
# assumption: the number of balls faced and runs scored is now capped at the
#             above conditions

import pandas as pd

points_according_to_runs = {i: [] for i in range(265)}

for balls in range(1, 202):
    for sixes in range(balls + 1):
        for fours in range(balls - sixes + 1):
            for threes in range(balls - sixes - fours + 1):
                for twos in range(balls - sixes - fours - threes + 1):
                    for singles in range(balls - sixes - fours - threes - twos + 1):
                        runs = sixes * 6 + fours * 4 + threes * 3 + twos * 2 + singles
                        if runs > 264:
                            continue
                        strikeRate = runs / balls
                        points = runs + 2 * sixes + fours
                        if runs >= 50:
                            points += 8
                        if runs >= 100:
                            points += 16
                        if runs == 0:
                            points -= 2
                        if strikeRate < 50:
                            points -= 6
                        elif strikeRate < 60:
                            points -= 4
                        elif strikeRate < 70:
                            points -= 2
                        points_according_to_runs[runs].append(points)


data = pd.DataFrame(points_according_to_runs)
data.to_csv('output.csv', index=False)
