from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
import sys

# Config
project_root = Path(__file__).resolve().parent.parent
input_html = project_root / 'reports' / 'report_with_screenshots.html'
output_png = project_root / 'reports' / 'report_with_screenshots.png'

if not input_html.exists():
    print('Input HTML not found:', input_html)
    sys.exit(1)

options = Options()
# Use headless mode
options.add_argument('--headless=new')
options.add_argument('--hide-scrollbars')
options.add_argument('--disable-gpu')
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
# start with a large window size; will resize to full page later
options.add_argument('--window-size=1600,1200')

service = Service(ChromeDriverManager().install())
with webdriver.Chrome(service=service, options=options) as driver:
    url = input_html.resolve().as_uri()
    driver.get(url)
    # wait for the page to stabilise
    time.sleep(0.8)

    # calculate full page size
    total_width = driver.execute_script('return document.documentElement.scrollWidth')
    total_height = driver.execute_script('return document.documentElement.scrollHeight')

    # set window size to full page
    driver.set_window_size(total_width, total_height)
    time.sleep(0.3)

    # take screenshot
    driver.save_screenshot(str(output_png))
    print('Saved screenshot to', output_png)
