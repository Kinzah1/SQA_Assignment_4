
import pytest
from decimal import Decimal
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "https://www.saucedemo.com/"
USERNAME = "standard_user"
PASSWORD = "secret_sauce"


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    browser = webdriver.Chrome(options=options)
    yield browser
    browser.quit()


def wait_for(driver, locator):
    return WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located(locator)
    )


def login(driver, username=USERNAME, password=PASSWORD):
    driver.get(BASE_URL)
    wait_for(driver, (By.ID, "user-name")).send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "login-button").click()


def add_product(driver, product="Sauce Labs Backpack"):
    locator = (
        By.XPATH,
        f"//div[@class='inventory_item' and .//div[text()='{product}']]//button"
    )
    wait_for(driver, locator).click()


def cart_items(driver):
    return driver.find_elements(By.CLASS_NAME, "cart_item")


def start_checkout(driver):
    driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()
    wait_for(driver, (By.ID, "checkout")).click()
    wait_for(driver, (By.CLASS_NAME, "checkout_info"))


def fill_customer_details(driver):
    wait_for(driver, (By.ID, "first-name")).send_keys("Kinza")
    driver.find_element(By.ID, "last-name").send_keys("Khatoon")
    driver.find_element(By.ID, "postal-code").send_keys("75300")


# TC01: Valid login
def test_TC01_valid_login(driver):
    login(driver)
    assert wait_for(driver, (By.CLASS_NAME, "inventory_list")).is_displayed()


# TC02: Invalid password
def test_TC02_invalid_password(driver):
    login(driver, password="wrong_password")
    error = wait_for(driver, (By.CLASS_NAME, "error-message-container"))
    assert "Username and password do not match" in error.text
    assert "saucedemo.com/" in driver.current_url


# TC03: Add product to cart
def test_TC03_add_product_to_cart(driver):
    login(driver)
    add_product(driver)
    driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()

    items = cart_items(driver)
    assert len(items) == 1
    assert items[0].find_element(
        By.CLASS_NAME, "inventory_item_name"
    ).text == "Sauce Labs Backpack"
    assert driver.find_element(By.CLASS_NAME, "cart_quantity").text == "1"


# TC04: Remove product
def test_TC04_remove_product(driver):
    login(driver)
    add_product(driver)
    driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()

    wait_for(driver, (By.ID, "remove-sauce-labs-backpack")).click()
    assert len(cart_items(driver)) == 0


# TC05: Checkout with missing field
def test_TC05_checkout_missing_field(driver):
    login(driver)
    add_product(driver)
    start_checkout(driver)

    wait_for(driver, (By.ID, "continue")).click()

    error = wait_for(driver, (By.CLASS_NAME, "error-message-container"))
    assert "First Name is required" in error.text
    assert "checkout-step-one" in driver.current_url


# TC06: Complete checkout
def test_TC06_complete_checkout(driver):
    login(driver)
    add_product(driver)
    start_checkout(driver)

    fill_customer_details(driver)
    driver.find_element(By.ID, "continue").click()

    wait_for(driver, (By.ID, "finish")).click()

    confirmation = wait_for(driver, (By.CLASS_NAME, "complete-header"))
    assert confirmation.text == "Thank you for your order!"


# TC07: Locked-out account
def test_TC07_locked_out_user(driver):
    login(driver, username="locked_out_user")

    error = wait_for(driver, (By.CLASS_NAME, "error-message-container"))
    assert "locked out" in error.text.lower()
    assert driver.find_element(By.ID, "login-button").is_displayed()


# TC08: Logout
def test_TC08_logout(driver):
    login(driver)
    wait_for(driver, (By.ID, "react-burger-menu-btn")).click()
    wait_for(driver, (By.ID, "logout_sidebar_link")).click()

    assert wait_for(driver, (By.ID, "login-button")).is_displayed()


# TC09: Product details
def test_TC09_product_details(driver):
    login(driver)

    item = wait_for(driver, (
        By.XPATH,
        "//div[@class='inventory_item' and .//div[text()='Sauce Labs Backpack']]"
    ))

    inventory_price = item.find_element(
        By.CLASS_NAME, "inventory_item_price"
    ).text

    item.find_element(By.CLASS_NAME, "inventory_item_name").click()

    name = wait_for(driver, (By.CLASS_NAME, "inventory_details_name"))
    price = driver.find_element(By.CLASS_NAME, "inventory_details_price")

    assert name.text == "Sauce Labs Backpack"
    assert price.text == inventory_price


# TC10: Sort price low to high
def test_TC10_sort_price_low_to_high(driver):
    login(driver)

    Select(wait_for(
        driver, (By.CLASS_NAME, "product_sort_container")
    )).select_by_value("lohi")

    prices = [
        Decimal(e.text.replace("$", ""))
        for e in driver.find_elements(By.CLASS_NAME, "inventory_item_price")
    ]

    assert prices == sorted(prices)


# TC11: Sort name Z to A
def test_TC11_sort_name_z_to_a(driver):
    login(driver)

    Select(wait_for(
        driver, (By.CLASS_NAME, "product_sort_container")
    )).select_by_value("za")

    names = [
        e.text for e in driver.find_elements(
            By.CLASS_NAME, "inventory_item_name"
        )
    ]

    assert names == sorted(names, reverse=True)


# TC12: Add two products
def test_TC12_add_two_products(driver):
    login(driver)
    add_product(driver, "Sauce Labs Backpack")
    add_product(driver, "Sauce Labs Bike Light")

    assert wait_for(driver, (By.CLASS_NAME, "shopping_cart_badge")).text == "2"

    driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()

    names = [
        e.find_element(By.CLASS_NAME, "inventory_item_name").text
        for e in cart_items(driver)
    ]

    assert "Sauce Labs Backpack" in names
    assert "Sauce Labs Bike Light" in names


# TC13: Continue shopping
def test_TC13_continue_shopping(driver):
    login(driver)
    add_product(driver)

    driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()
    wait_for(driver, (By.ID, "continue-shopping")).click()

    assert wait_for(driver, (By.CLASS_NAME, "inventory_list")).is_displayed()
    assert driver.find_element(By.CLASS_NAME, "shopping_cart_badge").text == "1"

    driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()

    names = [
        e.find_element(By.CLASS_NAME, "inventory_item_name").text
        for e in cart_items(driver)
    ]

    assert "Sauce Labs Backpack" in names


# TC14: Verify subtotal and total
def test_TC14_checkout_total(driver):
    login(driver)
    add_product(driver, "Sauce Labs Backpack")
    add_product(driver, "Sauce Labs Bike Light")

    start_checkout(driver)
    fill_customer_details(driver)
    driver.find_element(By.ID, "continue").click()

    wait_for(driver, (By.CLASS_NAME, "summary_subtotal_label"))

    subtotal_text = driver.find_element(
        By.CLASS_NAME, "summary_subtotal_label"
    ).text
    tax_text = driver.find_element(
        By.CLASS_NAME, "summary_tax_label"
    ).text
    total_text = driver.find_element(
        By.CLASS_NAME, "summary_total_label"
    ).text

    subtotal = Decimal(subtotal_text.split("$")[1])
    tax = Decimal(tax_text.split("$")[1])
    total = Decimal(total_text.split("$")[1])

    item_prices = [
        Decimal(e.text.replace("$", ""))
        for e in driver.find_elements(By.CLASS_NAME, "inventory_item_price")
    ]

    assert subtotal == sum(item_prices)
    assert total == subtotal + tax


# TC15: Cancel checkout
def test_TC15_cancel_checkout(driver):
    login(driver)
    add_product(driver)
    start_checkout(driver)

    wait_for(driver, (By.ID, "cancel")).click()

    assert "cart" in driver.current_url

    names = [
        e.find_element(By.CLASS_NAME, "inventory_item_name").text
        for e in cart_items(driver)
    ]

    assert "Sauce Labs Backpack" in names
