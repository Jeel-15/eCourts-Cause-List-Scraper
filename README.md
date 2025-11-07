# eCourts Cause List Scraper

A Streamlit web app that uses Selenium to interact with the eCourts cause list portal and download or extract cause lists as PDF/table. The app guides you through selecting State → District → Court Complex → Court, displays the captcha image to be entered manually, and then either provides a direct PDF link (if available) or extracts the cause-list table and exports it to a PDF.

⚖️ Important: This project automates a browser to interact with a public site. Respect the site's Terms of Service and robots policy. This app requires manual captcha entry — do not attempt to bypass or automate captcha solving.

---

## Features

- Interactive Streamlit UI for selecting state, district, complex and court.
- Shows captcha image from the website and accepts manual input.
- Submits the form (Civil/Criminal) and retrieves the cause list.
- If PDF is directly available, shows link to open it.
- If PDF is not available, extracts the HTML table and:
  - Displays the table in the Streamlit app.
  - Converts the extracted table to a well-formatted PDF using ReportLab and provides download.

---

## Files

- app.py (or main Streamlit script) — Streamlit + Selenium app
- (Other project files: requirements, supporting modules, etc.)

> Note: The code provided in the repository demonstrates how Selenium is used to navigate the eCourts site, grab the captcha screenshot, and parse the HTML table with BeautifulSoup. The PDF generation is done using ReportLab with wrapped cell content for better formatting.

---

## Prerequisites

- Python 3.8+
- Google Chrome (matching your chromedriver version)
- ChromeDriver installed and accessible via PATH, or use webdriver-manager (recommended)
- pip (to install Python packages)

Python packages used (install via pip):
- streamlit
- selenium
- beautifulsoup4
- pandas
- reportlab

You can install them with:

pip install streamlit selenium beautifulsoup4 pandas reportlab

Optional (recommended to avoid manual chromedriver management):

pip install webdriver-manager

---

## Installation & Setup

1. Clone the repository:

   git clone https://github.com/Jeel-15/eCourts-Cause-List-Scraper.git
   cd eCourts-Cause-List-Scraper

2. Create a virtual environment (recommended):

   python -m venv .venv
   source .venv/bin/activate   # Linux/macOS
   .venv\Scripts\activate      # Windows

3. Install dependencies:

   pip install -r requirements.txt

   If there is no requirements.txt, run:

   pip install streamlit selenium beautifulsoup4 pandas reportlab webdriver-manager

4. Ensure Chrome and chromedriver compatibility:
   - Either download a chromedriver matching your Chrome version and put it in PATH,
     or use webdriver-manager in the code to automatically download a compatible driver.

   Example of using webdriver-manager (code snippet):
   ```python
   from selenium import webdriver
   from webdriver_manager.chrome import ChromeDriverManager
   from selenium.webdriver.chrome.service import Service

   driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
   ```

---

## Running the App

Start Streamlit:

streamlit run app.py

(Replace `app.py` with the actual name of the main script if different.)

Notes:
- The sample code in the repo starts a Chrome browser via Selenium and stores the driver in Streamlit's session_state.
- By default, the example does not run Chrome in headless mode (the line to enable headless is commented). If you run on a server without display, enable headless by adding:
  chrome_options.add_argument("--headless=new")  # or "--headless" depending on chrome version

---

## How to use (UI flow)

1. Launch the Streamlit app.
2. Select the State and click "Load Districts".
3. Select District and click "Load Complexes".
4. Select Complex and click "Load Courts".
5. Select Court and click "Show Captcha" — the app will capture the site's captcha image and show it.
6. Enter the captcha text, select a date and case type (Civil/Criminal), then click "Download Cause List PDF".
7. The app attempts to find a direct PDF link. If found, it shows the link. If not, it parses the HTML table and:
   - Shows it in the app.
   - Offers a generated PDF for download.

---

## How extraction works (brief)

- extract_table(html): Uses BeautifulSoup to find the table with id `dispTable`, cleans rows, groups section headers, and builds a pandas DataFrame with columns: Section, Sr No, Cases, Party Name, Advocate.
- save_pdf(df): Converts the DataFrame to a ReportLab table with wrapped Paragraphs for line-wrapping, styles the table and produces an in-memory PDF (BytesIO) for download.

---

## Troubleshooting

- selenium.common.exceptions.SessionNotCreatedException: ChromeDriver version mismatch. Make sure ChromeDriver matches your Chrome browser version. Use webdriver-manager to avoid this.
- "Element not found" errors: Site may have changed IDs/XPaths — inspect the page and update selectors.
- Running on a headless server:
  - Enable headless chrome flag.
  - Add arguments: --no-sandbox, --disable-dev-shm-usage
  - Provide correct DISPLAY or use headless.
- Streamlit session persists driver: Make sure to close driver gracefully (driver.quit()) when the app is stopped or re-deployed to free resources. You can hook into session or provide a "Close browser" button that calls driver.quit() and clears session_state["driver"].

---

## Security & Legal

- Captcha is presented for a reason; this app requires manual captcha entry. Automated captcha solving or bypass is not supported and may be illegal / against the target site's terms.
- Respect rate limits and use the tool responsibly.
- Do not use this script to mass-download or overload the eCourts site.

---

## Improvements & TODO

- Add webdriver-manager to the project to auto-manage chromedriver.
- Add graceful driver lifecycle management (close on exit).
- Add unit tests for table extraction with sample HTML.
- Add Dockerfile for containerized deployment (include matching Chrome + chromedriver).
- Add deployment instructions for platforms like Streamlit Cloud or Heroku (note: hosting a Selenium-driven browser remotely requires additional setup).

---


## Contact

Maintainer: Jeel-15  
Repository: https://github.com/Jeel-15/eCourts-Cause-List-Scraper

If you'd like, I can:
- generate a requirements.txt,
- add webdriver-manager integration into the code,
- create a Dockerfile and example systemd service for running on a server,
- or produce a small unit test that validates extract_table() against a sample HTML snippet.
