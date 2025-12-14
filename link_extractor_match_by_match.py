import csv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup


def scrape_links_and_save(player_id: str, match_format: int, output_file: str = "player_links.csv"):
    """
    Scrapes the last column links and the corresponding match dates from a player's stats page
    on ESPN Cricinfo and saves them into a CSV file.

    Parameters:
    - player_id (str): The ID of the player.
    - match_format (int): The format type (Tests: 1, ODIs: 2, T20Is: 3, T20s: 6, etc.).
    - output_file (str): The name of the CSV file to save the data (default: "player_links.csv").
    """

    # Construct the URL
    url = f"https://stats.espncricinfo.com/ci/engine/player/{player_id}.html?class={match_format};template=results;type=bowling;view=innings"

    # Configure Selenium options
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run in headless mode
    service = Service()  # Ensure ChromeDriver is accessible

    # Initialize WebDriver
    driver = webdriver.Chrome(service=service, options=chrome_options)

    # Open the webpage
    driver.get(url)

    # Get page source
    html = driver.page_source

    # Close the browser
    driver.quit()

    # Parse HTML using BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")

    # Find all tables
    tables = soup.find_all("table")

    # Ensure the table exists
    if len(tables) > 3:
        table = tables[3]  # Select the 4th table (index 3)

        # Find tbody
        tbody = table.find("tbody")

        # Extract rows
        rows = tbody.find_all("tr") if tbody else []

        # Prepare data for CSV
        data = []

        for row in rows:
            cols = row.find_all("td")
            if len(cols) >= 2:  # Ensure the row has at least two columns
                date_col = cols[-2].text.strip()  # Extract date from second-last column
                last_col = cols[-1]  # Select last <td>
                link = last_col.find("a")  # Find <a> inside <td>
                if link and link.has_attr("href"):
                    absolute_link = "https://stats.espncricinfo.com" + link["href"]
                    data.append([player_id, date_col, absolute_link])  # Store Player ID, Date, and Match Link

        # Save to CSV
        with open(output_file, mode="a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerows(data)

        print(f"Saved {len(data)} links for Player ID {player_id} into {output_file}")
    else:
        print(f"Table not found for Player ID {player_id}")


player_ids = [
    381743, 823509, 959767, 547749, 277906, 1211825, 959769, 959771, 629058, 824541,
    56029, 1139511, 990023, 990031, 56025, 629063, 348049, 1139523, 436677, 1139520,
    330902, 1210511, 538506, 440970, 921509, 935553, 974087, 1161050, 533956, 819429,
    352048, 25913, 793463, 568136, 974175, 1326798, 1276921, 1182529
]

formats = [2, 3, 6, 21]

for player_id in player_ids:
    for format in formats:
        scrape_links_and_save(player_id, format, "player_links_date_wise.csv")
