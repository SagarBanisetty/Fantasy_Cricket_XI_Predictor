import pulp

players = [
    {"id": 0,  "name": "Player1",  "credits": 9.0,  "points": 100, "role": "WK",   "team": "TeamA"},
    {"id": 1,  "name": "Player2",  "credits": 9.5,  "points": 110, "role": "BAT",  "team": "TeamA"},
    {"id": 2,  "name": "Player3",  "credits": 8.5,  "points": 90,  "role": "BAT",  "team": "TeamA"},
    {"id": 3,  "name": "Player4",  "credits": 10.0, "points": 120, "role": "BAT",  "team": "TeamB"},
    {"id": 4,  "name": "Player5",  "credits": 9.0,  "points": 95,  "role": "BAT",  "team": "TeamB"},
    {"id": 5,  "name": "Player6",  "credits": 8.0,  "points": 85,  "role": "BAT",  "team": "TeamB"},
    {"id": 6,  "name": "Player7",  "credits": 9.5,  "points": 105, "role": "AR",   "team": "TeamA"},
    {"id": 7,  "name": "Player8",  "credits": 10.0, "points": 115, "role": "AR",   "team": "TeamA"},
    {"id": 8,  "name": "Player9",  "credits": 9.0,  "points": 100, "role": "AR",   "team": "TeamB"},
    {"id": 9,  "name": "Player10", "credits": 8.5,  "points": 95,  "role": "AR",   "team": "TeamB"},
    {"id": 10, "name": "Player11", "credits": 9.0,  "points": 92,  "role": "BOWL", "team": "TeamA"},
    {"id": 11, "name": "Player12", "credits": 10.0, "points": 125, "role": "BOWL", "team": "TeamA"},
    {"id": 12, "name": "Player13", "credits": 9.0,  "points": 99,  "role": "BOWL", "team": "TeamA"},
    {"id": 13, "name": "Player14", "credits": 8.5,  "points": 88,  "role": "BOWL", "team": "TeamB"},
    {"id": 14, "name": "Player15", "credits": 9.5,  "points": 102, "role": "BOWL", "team": "TeamB"},
    {"id": 15, "name": "Player16", "credits": 8.0,  "points": 87,  "role": "WK",   "team": "TeamB"},
    {"id": 16, "name": "Player17", "credits": 9.0,  "points": 105, "role": "WK",   "team": "TeamB"},
    {"id": 17, "name": "Player18", "credits": 9.5,  "points": 100, "role": "BAT",  "team": "TeamA"},
    {"id": 18, "name": "Player19", "credits": 8.5,  "points": 90,  "role": "AR",   "team": "TeamB"},
    {"id": 19, "name": "Player20", "credits": 9.0,  "points": 110, "role": "BOWL", "team": "TeamB"},
    {"id": 20, "name": "Player21", "credits": 8.5,  "points": 95,  "role": "BAT",  "team": "TeamA"},
    {"id": 21, "name": "Player22", "credits": 9.5,  "points": 102, "role": "AR",   "team": "TeamA"},
]

prob = pulp.LpProblem("Dream_11_Cricket_Team_Selection", pulp.LpMaximize)

#   Decision variables:
#   x[i] = 1 if player i is selected; 0 otherwise.
#   c[i] = 1 if player i is chosen as captain; 0 otherwise.
#   v[i] = 1 if player i is chosen as vice captain; 0 otherwise.


num_players = len(players)
x = pulp.LpVariable.dicts("Select", range(num_players), cat=pulp.LpBinary)
c = pulp.LpVariable.dicts("Captain", range(num_players), cat=pulp.LpBinary)
v = pulp.LpVariable.dicts("ViceCaptain", range(num_players), cat=pulp.LpBinary)

# --- Constraints ---

# No. 1. Exactly 11 players must be selected.
prob += pulp.lpSum([x[i] for i in range(num_players)]) == 11, "Total_players"

# No. 2. Total credits must not exceed 100.
prob += pulp.lpSum([players[i]["credits"] * x[i] for i in range(num_players)]) <= 100, "Credit_limit"

# No. 3. Exactly one captain and one vice captain must be chosen.
prob += pulp.lpSum([c[i] for i in range(num_players)]) == 1, "One_captain"
prob += pulp.lpSum([v[i] for i in range(num_players)]) == 1, "One_vice_captain"

# No. 4. A player can only be captain or vice captain if he is selected.
for i in range(num_players):
    prob += c[i] <= x[i], f"Captain_if_selected_{i}"
    prob += v[i] <= x[i], f"ViceCaptain_if_selected_{i}"
    # Prevent any player from being both captain and vice captain.
    prob += c[i] + v[i] <= x[i], f"No_double_designation_{i}"

# No. 5. At least one player from each team must be selected.
teams = set(player["team"] for player in players)
for team in teams:
    prob += pulp.lpSum([x[i] for i in range(num_players) if players[i]["team"] == team]) >= 1, f"Team_{team}_constraint"

# No. 6. At least one player from each role category must be selected.
roles = ["WK", "BAT", "AR", "BOWL"]
for role in roles:
    prob += pulp.lpSum([x[i] for i in range(num_players) if players[i]["role"] == role]) >= 1, f"Role_{role}_constraint"

objective = pulp.lpSum([
    players[i]["points"] * x[i] + players[i]["points"] * c[i] + 0.5 * players[i]["points"] * v[i]
    for i in range(num_players)
])
prob += objective

solver = pulp.PULP_CBC_CMD(msg=0)
result_status = prob.solve(solver)

if pulp.LpStatus[prob.status] == "Optimal":
    print("Selected Fantasy Team:")
    total_credits = 0
    team_points = 0
    captain = None
    vice_captain = None

    for i in range(num_players):
        if x[i].varValue == 1:
            designation = ""
            if c[i].varValue == 1:
                designation = "(C)"
                captain = players[i]
            elif v[i].varValue == 1:
                designation = "(VC)"
                vice_captain = players[i]
            print(f"{players[i]['name']} - Role: {players[i]['role']}, Team: {players[i]['team']}, Credits: {players[i]['credits']}, Points: {players[i]['points']} {designation}")
            total_credits += players[i]["credits"]
            # Each selected player gives his base points. Then later we add captain/vice captain bonus.
            team_points += players[i]["points"]
    # Add extra bonus: captain gets extra points (equal to his original points) and vice captain extra 0.5 times.
    if captain:
        team_points += captain["points"]
    if vice_captain:
        team_points += 0.5 * vice_captain["points"]

    print("\nTeam Summary:")
    print(f"Total Credits Used: {total_credits}")
    print(f"Total Fantasy Points (with multipliers): {team_points}")
else:
    print("No optimal solution found. Check constraints.")
