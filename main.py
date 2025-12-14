import time

import pandas as pd
from selenium import webdriver
import time

driver = webdriver.Chrome()
dataset = pd.read_csv("OverallData.csv")

cnt = 0
def generate_link(data_type, play_format, number):
    stats_guru_link = f"https://stats.espncricinfo.com/ci/engine/player/{number}.html?class={play_format};template=results;type={data_type};view=innings"
    driver.get(stats_guru_link)

for i in range(len(dataset)):
    player_id = dataset.loc[i]["Player ID"]
    playFormat = 2
    dataType = "batting"
    generate_link(dataType, playFormat, player_id)
    cnt += 1

print(cnt)


