from playwright.sync_api import sync_playwright
import time

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://google.com")
    time.sleep(2)
    page.fill('textarea[name="q"]', "Unidad Cero AI agente")
    page.press('textarea[name="q"]', "Enter")
    time.sleep(3)
    browser.close()