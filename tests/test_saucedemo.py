
import pytest
from decimal import Decimal
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "https://www.saucedemo.com/"
USERNAME = "standard_user"
PASSWORD = "secret_sauce"
WAIT = 30


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    browser = webdriver.Chrome(options=options)
    browser.set_page_load_timeout(60)
    yield browser
    browser.quit()


def wait_for(driver, locator):
    return WebDriverWait(driver, WAIT).until(
        EC.visibility_of_element_located(locator)
    )


def wait_click(driver, locator):
    element = WebDriverWait(driver, WAIT).until(
        EC.element_to_be_clickable(locator)
    )
    element.click()
    return element


def login(driver, username=USERNAME, password=PASSWORD):
    driver.get(BASE_URL)
    wait_for(driver, (By.ID, "user-name")).send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    wait_click(driver, (By.ID, "login-button"))


def add_product(driver, product="Sauce Labs Backpack"):
    locator = (
        By.XPATH,
        f"//div[contains(@class,'inventory_item') "
        f"and .//div[text()='{product}']]//button"
    )
    wait_click(driver, locator)
    WebDriverWait(driver, WAIT).until(
        EC.text_to_be_present_in_element(locator, "Remove")
    )


def cart_items(driver):
    return driver.find_elements(By.CLASS_NAME, "cart_item")


def start_checkout(driver):
    wait_click(driver, (By.CLASS_NAME, "shopping_cart_link"))
    wait_for(driver, (By.CLASS_NAME, "cart_list"))
    wait_click(driver, (By.ID, "checkout"))
    wait_for(driver, (By.ID, "first-name"))


def fill_customer_details(driver):
    wait_for(driver, (By.ID, "first-name")).send_keys("Kinza")
    driver.find_element(By.ID, "last-name").send_keys("Khatoon")
    driver.find_element(By.ID, "postal-code").send_keys("75300")


# TC01: Valid login

def test_TC01_valid_login(driver):
    login(driver)
    assert wait_for(
        driver, (By.CLASS_NAME, "inventory_list")
    ).is_displayed()

# TC02: Invalid password
def test_TC02_invalid_password(driver):
    login(driver, password="wrong_password")
    error = wait_for(driver, (By.CLASS_NAME, "error-message-container"))
    assert "Username and password do not match" in error.text


# TC03: Add product to cart
def test_TC03_add_product_to_cart(driver):
    login(driver)
    add_product(driver)

    assert wait_for(
        driver, (By.CLASS_NAME, "shopping_cart_badge")
    ).text == "1"

    wait_click(driver, (By.CLASS_NAME, "shopping_cart_link"))
    item = wait_for(driver, (By.CLASS_NAME, "cart_item"))

    assert item.find_element(
        By.CLASS_NAME, "inventory_item_name"
    ).text == "Sauce Labs Backpack"
    assert item.find_element(
        By.CLASS_NAME, "cart_quantity"
    ).text == "1"


# TC04: Remove product

def test_TC04_remove_product(driver):
    login(driver)
    add_product(driver)

    wait_click(driver, (By.CLASS_NAME, "shopping_cart_link"))

    WebDriverWait(driver, WAIT).until(
        lambda d: d.find_element(
            By.ID, "remove-sauce-labs-backpack"
        ).is_displayed()
    )

    wait_click(driver, (By.ID, "remove-sauce-labs-backpack"))

    WebDriverWait(driver, WAIT).until(
        lambda d: len(d.find_elements(
            By.CLASS_NAME, "cart_item"
        )) == 0
    )

    assert len(driver.find_elements(
        By.CLASS_NAME, "cart_item"
    )) == 0



# TC05: Checkout with missing field
def test_TC05_checkout_missing_field(driver):
    login(driver)
    add_product(driver)
    start_checkout(driver)

    wait_click(driver, (By.ID, "continue"))

    error = wait_for(driver, (By.CLASS_NAME, "error-message-container"))
    assert "First Name is required" in error.text


# TC06: Complete checkout
def test_TC06_complete_checkout(driver):
    login(driver)
    add_product(driver)
    start_checkout(driver)

    fill_customer_details(driver)
    wait_click(driver, (By.ID, "continue"))

    wait_for(driver, (By.ID, "finish"))
    wait_click(driver, (By.ID, "finish"))

    confirmation = wait_for(
        driver, (By.CLASS_NAME, "complete-header")
    )
    assert confirmation.text == "Thank you for your order!"


# TC07: Locked-out account
def test_TC07_locked_out_user(driver):
    login(driver, username="locked_out_user")

    error = wait_for(driver, (By.CLASS_NAME, "error-message-container"))
    assert "locked out" in error.text.lower()


# TC08: Logout
def test_TC08_logout(driver):
    login(driver)
    wait_click(driver, (By.ID, "react-burger-menu-btn"))
    wait_click(driver, (By.ID, "logout_sidebar_link"))

    assert wait_for(driver, (By.ID, "login-button")).is_displayed()


# TC09: Product details
def test_TC09_product_details(driver):
    login(driver)

    item = wait_for(driver, (
        By.XPATH,
        "//div[contains(@class,'inventory_item') "
        "and .//div[text()='Sauce Labs Backpack']]"
    ))

    inventory_price = item.find_element(
        By.CLASS_NAME, "inventory_item_price"
    ).text

    wait_click(driver, (
        By.XPATH,
        "//div[contains(@class,'inventory_item') "
        "and .//div[text()='Sauce Labs Backpack']]"
        "//div[contains(@class,'inventory_item_name')]"
    ))

    name = wait_for(driver, (By.CLASS_NAME, "inventory_details_name"))
    price = wait_for(driver, (By.CLASS_NAME, "inventory_details_price"))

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
        for e in driver.find_elements(
            By.CLASS_NAME, "inventory_item_price"
        )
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

    assert wait_for(
        driver, (By.CLASS_NAME, "shopping_cart_badge")
    ).text == "2"

    wait_click(driver, (By.CLASS_NAME, "shopping_cart_link"))

    WebDriverWait(driver, WAIT).until(
        lambda d: len(cart_items(d)) == 2
    )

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

    wait_click(driver, (By.CLASS_NAME, "shopping_cart_link"))
    wait_click(driver, (By.ID, "continue-shopping"))

    wait_for(driver, (By.CLASS_NAME, "inventory_list"))

    assert wait_for(
        driver, (By.CLASS_NAME, "shopping_cart_badge")
    ).text == "1"

    wait_click(driver, (By.CLASS_NAME, "shopping_cart_link"))

    item = wait_for(driver, (By.CLASS_NAME, "cart_item"))
    assert item.find_element(
        By.CLASS_NAME, "inventory_item_name"
    ).text == "Sauce Labs Backpack"


# TC14: Verify subtotal and total
def test_TC14_checkout_total(driver):
    login(driver)
    add_product(driver, "Sauce Labs Backpack")
    add_product(driver, "Sauce Labs Bike Light")

    start_checkout(driver)
    fill_customer_details(driver)
    wait_click(driver, (By.ID, "continue"))

    subtotal_text = wait_for(
        driver, (By.CLASS_NAME, "summary_subtotal_label")
    ).text

    tax_text = wait_for(
        driver, (By.CLASS_NAME, "summary_tax_label")
    ).text

    total_text = wait_for(
        driver, (By.CLASS_NAME, "summary_total_label")
    ).text

    subtotal = Decimal(subtotal_text.split("$")[1])
    tax = Decimal(tax_text.split("$")[1])
    total = Decimal(total_text.split("$")[1])

    assert subtotal == Decimal("39.98")
    assert total == subtotal + tax


# TC15: Cancel checkout
def test_TC15_cancel_checkout(driver):
    login(driver)
    add_product(driver)

    wait_click(driver, (By.CLASS_NAME, "shopping_cart_link"))
    wait_for(driver, (By.CLASS_NAME, "cart_list"))

    wait_click(driver, (By.ID, "checkout"))
    wait_for(driver, (By.ID, "first-name"))

    wait_click(driver, (By.ID, "cancel"))

    # Cancel from checkout step one returns to the cart.
    wait_for(driver, (By.CLASS_NAME, "cart_list"))

    item = wait_for(driver, (By.CLASS_NAME, "cart_item"))

    assert item.find_element(
        By.CLASS_NAME, "inventory_item_name"
    ).text == "Sauce Labs Backpack"
