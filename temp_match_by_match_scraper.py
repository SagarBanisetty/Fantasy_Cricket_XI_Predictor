import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

# Initialize the Chrome driver in headless mode
options = Options()
options.add_argument('--headless')
driver = webdriver.Chrome(options=options)

# Read the dataset containing player IDs
dataset = pd.read_csv(r"C:\Users\yuvar\OneDrive\Desktop\Dream 11\DJ\OverallData.csv")

data_types = ['batting', 'bowling', 'fielding']  # The types of data to extract
play_format = 2  # Format code (e.g., 2 for ODIs)

all_match_data = []

for i in range(len(dataset)):
    player_id = dataset.loc[i]['Player ID']  # Extract player ID
    player_name = dataset.loc[i].get('Name', 'Unknown')  # Extract player name if available

    # Base URL for stats
    base_url = f"https://stats.espncricinfo.com/ci/engine/player/{player_id}.html?class={play_format};template=results;view=innings&type="

    # Dictionary to store dataframes
    dataframes = {}

    # Loop through each data type
    for data_type in data_types:
        # Construct the URL for each data type
        stats_url = base_url + data_type

        # Navigate to the URL
        driver.get(stats_url)
        time.sleep(2)  # Wait for the page to load

        # Get the page source and read the HTML tables using pandas
        html = driver.page_source
        tables = pd.read_html(html)

        # Find the table containing the match by match list
        match_by_match_table = None
        for tbl in tables:
            if 'Opposition' in tbl.columns:
                match_by_match_table = tbl
                break

        # Check if the table was found and store it
        if match_by_match_table is not None:
            match_by_match_table['Player ID'] = player_id
            match_by_match_table['Name'] = player_name
            dataframes[data_type] = match_by_match_table
        else:
            print(f"{data_type.capitalize()} data not found for player {player_name}.")

    # Merge the dataframes on common columns
    if 'batting' in dataframes:
        combined_df = dataframes['batting']
        for data_type in ['bowling', 'fielding']:
            if data_type in dataframes:
                combined_df = pd.merge(combined_df, dataframes[data_type], on=['Opposition', 'Ground', 'Start Date'], how='outer', suffixes=('', f'_{data_type}'))
        all_match_data.append(combined_df)

    # Print progress
    print(f"Completed {i + 1} out of {len(dataset)} players.")

# Close the browser driver
driver.quit()

# Combine all player data into a single DataFrame
final_df = pd.concat(all_match_data, ignore_index=True)

# Export the combined dataframe to a single Excel file
final_df.to_excel(r'C:\Users\yuvar\OneDrive\Desktop\Dream 11\DJ\all_players_match_data.xlsx', index=False)

print("Data exported successfully.")
