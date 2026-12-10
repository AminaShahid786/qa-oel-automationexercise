import csv
from pathlib import Path
import pytest
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = "https://automationexercise.com"
CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "login_data.csv"


def load_login_data():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1366,768")
    drv = webdriver.Chrome(options=options)
    yield drv
    drv.quit()


@pytest.mark.parametrize("row", load_login_data(), ids=lambda r: r["case_name"])
def test_login_data_driven_from_csv(driver, row):
    wait = WebDriverWait(driver, 15)
    driver.get(f"{BASE_URL}/login")

    email_input = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "input[data-qa='login-email']")))
    pass_input = driver.find_element(By.CSS_SELECTOR, "input[data-qa='login-password']")
    login_btn = driver.find_element(By.CSS_SELECTOR, "button[data-qa='login-button']")

    email_input.clear()
    email_input.send_keys(row["email"])
    pass_input.clear()
    pass_input.send_keys(row["password"])
    login_btn.click()

    if row["expected_outcome"] == "logged_in":
        logged_in_el = wait.until(EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Logged in as')]")))
        assert "Logged in as" in logged_in_el.text
    else:
        err_el = wait.until(
            EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Your email or password is incorrect!')]"))
        )
        assert "Your email or password is incorrect!" in err_el.text


def test_product_search_valid(driver):
    wait = WebDriverWait(driver, 15)
    driver.get(f"{BASE_URL}/products")

    search_box = wait.until(EC.visibility_of_element_located((By.ID, "search_product")))
    search_box.clear()
    search_box.send_keys("Top")
    driver.find_element(By.ID, "submit_search").click()

    heading = wait.until(EC.visibility_of_element_located((By.XPATH, "//h2[contains(text(), 'Searched Products')]")))
    assert "SEARCHED PRODUCTS" in heading.text.upper()


def test_cart_quantity_valid_boundary(driver):
    wait = WebDriverWait(driver, 15)
    driver.get(f"{BASE_URL}/product_details/1")

    qty_input = wait.until(EC.visibility_of_element_located((By.ID, "quantity")))
    qty_input.clear()
    qty_input.send_keys("3")
    driver.find_element(By.CSS_SELECTOR, "button.cart").click()

    view_cart_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//u[text()='View Cart']")))
    view_cart_link.click()

    cart_qty = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "td.cart_quantity button")))
    assert cart_qty.text.strip() == "3"


def test_ui_and_api_product_match(driver):
    wait = WebDriverWait(driver, 15)
    driver.get(f"{BASE_URL}/product_details/1")
    ui_title = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".product-information h2"))).text.strip()

    resp = requests.get(f"{BASE_URL}/api/productsList", timeout=15)
    assert resp.status_code == 200
    products = resp.json().get("products", [])
    prod_1 = next((p for p in products if p.get("id") == 1), None)
    assert prod_1 is not None
    assert prod_1.get("name") == ui_title