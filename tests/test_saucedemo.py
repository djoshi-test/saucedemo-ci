"""
Minimal Selenium test suite against saucedemo.com (a public site built
specifically for practicing test automation).

3 tests:
1. Valid login succeeds
2. Invalid login shows an error
3. Adding an item to the cart updates the cart badge

Run locally:
    pytest tests/ -v

Run headless (what CI will do):
    HEADLESS=true pytest tests/ -v
"""

import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "https://www.saucedemo.com/"


@pytest.fixture
def driver():
    options = Options()
    if os.getenv("HEADLESS", "true").lower() == "true":
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,800")

    drv = webdriver.Chrome(options=options)
    drv.implicitly_wait(5)
    yield drv
    drv.quit()


def login(driver, username="standard_user", password="secret_sauce"):
    driver.get(BASE_URL)
    driver.find_element(By.ID, "user-name").send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "login-button").click()


def test_valid_login_succeeds(driver):
    login(driver)
    WebDriverWait(driver, 5).until(EC.url_contains("inventory.html"))
    assert "inventory.html" in driver.current_url


def test_invalid_login_shows_error(driver):
    login(driver, username="standard_user", password="wrong_password")
    error = WebDriverWait(driver, 5).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='error']"))
    )
    assert "Username and password do not match" in error.text


def test_add_item_updates_cart_badge(driver):
    login(driver)
    WebDriverWait(driver, 5).until(EC.url_contains("inventory.html"))

    driver.find_element(By.ID, "add-to-cart-sauce-labs-backpack").click()

    badge = WebDriverWait(driver, 5).until(
        EC.visibility_of_element_located((By.CLASS_NAME, "shopping_cart_badge"))
    )
    assert badge.text == "1"
