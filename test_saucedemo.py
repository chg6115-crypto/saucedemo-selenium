import os
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "https://www.saucedemo.com"
PASSWORD = "secret_sauce"
DELAY = 0.5       # 동작 사이 대기(초). 눈으로 볼 필요 없으면 0
HEADLESS = False  # True면 브라우저 창 없이 실행
SCREENSHOT_DIR = "screenshots"

driver = None


# ======================================================
# 도우미 함수
# ======================================================

def open_browser():
    global driver
    options = webdriver.ChromeOptions()
    # 로그인 후 뜨는 크롬 "비밀번호 유출" 경고창 끄기
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    if HEADLESS:
        options.add_argument("--headless=new")
    driver = webdriver.Chrome(options=options)
    driver.get(BASE_URL)


def find(selector):
    """요소가 화면에 보일 때까지 최대 10초 기다렸다가 찾기 (CSS 선택자)"""
    return WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, selector)))


def find_all(selector):
    return driver.find_elements(By.CSS_SELECTOR, selector)


def click(selector):
    WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))).click()
    time.sleep(DELAY)


def type_text(selector, text):
    find(selector).send_keys(text)
    time.sleep(DELAY)


def login(username, password=PASSWORD):
    type_text("#user-name", username)
    type_text("#password", password)
    click("#login-button")


def error_text():
    return find('[data-test="error"]').text


def cart_count():
    """장바구니 아이콘 숫자. 배지가 없으면 0"""
    badges = find_all(".shopping_cart_badge")
    return int(badges[0].text) if badges else 0


def price_of(element):
    return float(element.text.replace("$", ""))


# ======================================================
# 로그인
# ======================================================

def tc01_login_success():
    """TC01. 정상 계정으로 로그인하면 상품 목록 페이지로 이동"""
    login("standard_user")
    assert "inventory" in driver.current_url, f"주소 이상: {driver.current_url}"
    assert find(".title").text == "Products", "페이지 제목이 Products가 아님"


def tc02_login_wrong_password():
    """TC02. 잘못된 비밀번호 입력 시 에러 메시지 노출"""
    login("standard_user", "wrong_password")
    assert "do not match" in error_text(), f"에러 문구 다름: {error_text()}"
    assert "inventory" not in driver.current_url, "틀린 비번인데 로그인됨"


def tc03_login_locked_user():
    """TC03. 잠긴 계정으로 로그인 시 잠김 안내 노출"""
    login("locked_out_user")
    assert "locked out" in error_text(), f"에러 문구 다름: {error_text()}"


def tc04_login_empty_username():
    """TC04. 아이디 미입력 시 아이디 필수 안내 노출"""
    type_text("#password", PASSWORD)
    click("#login-button")
    assert "Username is required" in error_text(), f"에러 문구 다름: {error_text()}"


def tc05_login_empty_password():
    """TC05. 비밀번호 미입력 시 비밀번호 필수 안내 노출"""
    type_text("#user-name", "standard_user")
    click("#login-button")
    assert "Password is required" in error_text(), f"에러 문구 다름: {error_text()}"


def tc06_access_without_login():
    """TC06. 로그인 없이 상품 페이지 주소로 직접 접근하면 차단"""
    driver.get(BASE_URL + "/inventory.html")
    time.sleep(DELAY)
    assert "inventory" not in driver.current_url, "로그인 없이 접근됨"
    assert "when you are logged in" in error_text(), f"에러 문구 다름: {error_text()}"


# ======================================================
# 상품 목록
# ======================================================

def tc07_product_count():
    """TC07. 상품 목록에 상품 6개 노출"""
    login("standard_user")
    find(".inventory_list")
    items = find_all(".inventory_item")
    assert len(items) == 6, f"상품 개수 이상: {len(items)}개"


def tc08_sort_price_low_to_high():
    """TC08. 가격 낮은순 정렬 시 가격이 오름차순"""
    login("standard_user")
    Select(find(".product_sort_container")).select_by_value("lohi")
    time.sleep(DELAY)
    prices = [price_of(p) for p in find_all(".inventory_item_price")]
    assert prices == sorted(prices), f"정렬 안 됨: {prices}"


def tc09_sort_name_z_to_a():
    """TC09. 이름 Z→A 정렬 시 이름이 역순"""
    login("standard_user")
    Select(find(".product_sort_container")).select_by_value("za")
    time.sleep(DELAY)
    names = [n.text for n in find_all(".inventory_item_name")]
    assert names == sorted(names, reverse=True), f"정렬 안 됨: {names}"


# ======================================================
# 장바구니
# ======================================================

def tc10_add_to_cart():
    """TC10. 상품 담기 시 장바구니 숫자 1, 버튼이 Remove로 변경"""
    login("standard_user")
    click("#add-to-cart-sauce-labs-backpack")
    assert cart_count() == 1, f"장바구니 숫자 이상: {cart_count()}"
    assert find("#remove-sauce-labs-backpack").text == "Remove", "버튼이 Remove로 안 바뀜"


def tc11_remove_from_cart():
    """TC11. 담았던 상품을 빼면 장바구니 숫자 사라짐"""
    login("standard_user")
    click("#add-to-cart-sauce-labs-backpack")
    click("#remove-sauce-labs-backpack")
    assert cart_count() == 0, f"장바구니가 비워지지 않음: {cart_count()}"


def tc12_cart_shows_added_items():
    """TC12. 장바구니 페이지에 담은 상품들이 그대로 보임"""
    login("standard_user")
    click("#add-to-cart-sauce-labs-backpack")
    click("#add-to-cart-sauce-labs-bike-light")
    click(".shopping_cart_link")
    names = sorted(n.text for n in find_all(".inventory_item_name"))
    expected = sorted(["Sauce Labs Backpack", "Sauce Labs Bike Light"])
    assert names == expected, f"장바구니 상품 다름: {names}"


# ======================================================
# 결제
# ======================================================

def go_to_checkout_info():
    login("standard_user")
    click("#add-to-cart-sauce-labs-backpack")
    click("#add-to-cart-sauce-labs-bike-light")
    click(".shopping_cart_link")
    click("#checkout")


def tc13_checkout_complete():
    """TC13. 배송 정보 입력 후 결제 완료 메시지 노출"""
    go_to_checkout_info()
    type_text("#first-name", "Hee")
    type_text("#last-name", "Kang")
    type_text("#postal-code", "12345")
    click("#continue")
    click("#finish")
    assert find(".complete-header").text == "Thank you for your order!", "완료 문구 다름"
    assert cart_count() == 0, "결제 후 장바구니가 비워지지 않음"


def tc14_checkout_empty_first_name():
    """TC14. 이름 미입력 시 이름 필수 안내 노출"""
    go_to_checkout_info()
    type_text("#last-name", "Kang")
    type_text("#postal-code", "12345")
    click("#continue")
    assert "First Name is required" in error_text(), f"에러 문구 다름: {error_text()}"


def tc15_checkout_total_price():
    """TC15. 결제 요약의 상품 합계가 담은 상품 가격의 합과 일치"""
    go_to_checkout_info()
    type_text("#first-name", "Hee")
    type_text("#last-name", "Kang")
    type_text("#postal-code", "12345")
    click("#continue")
    item_prices = [price_of(p) for p in find_all(".cart_item .inventory_item_price")]
    subtotal = float(find(".summary_subtotal_label").text.split("$")[1])
    tax = float(find(".summary_tax_label").text.split("$")[1])
    total = float(find(".summary_total_label").text.split("$")[1])
    assert round(sum(item_prices), 2) == subtotal, f"상품 합계 불일치: {item_prices} vs {subtotal}"
    assert round(subtotal + tax, 2) == total, f"총액 불일치: {subtotal} + {tax} vs {total}"


# ======================================================
# 로그아웃
# ======================================================

def tc16_logout():
    """TC16. 로그아웃 시 로그인 페이지로 이동"""
    login("standard_user")
    click("#react-burger-menu-btn")
    click("#logout_sidebar_link")
    assert find("#login-button").is_displayed(), "로그인 페이지가 아님"
    assert "inventory" not in driver.current_url, f"주소 이상: {driver.current_url}"


# ======================================================
# 실행
# ======================================================

TESTS = [
    tc01_login_success, tc02_login_wrong_password, tc03_login_locked_user,
    tc04_login_empty_username, tc05_login_empty_password, tc06_access_without_login,
    tc07_product_count, tc08_sort_price_low_to_high, tc09_sort_name_z_to_a,
    tc10_add_to_cart, tc11_remove_from_cart, tc12_cart_shows_added_items,
    tc13_checkout_complete, tc14_checkout_empty_first_name, tc15_checkout_total_price,
    tc16_logout,
]

if __name__ == "__main__":
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    results = {"PASS": 0, "FAIL": 0, "ERROR": 0}

    for test in TESTS:
        status, detail = "PASS", ""
        try:
            open_browser()          # 테스트마다 새 브라우저로 시작 (서로 영향 X)
            test()
        except AssertionError as e:
            status, detail = "FAIL", str(e)
        except Exception as e:
            status, detail = "ERROR", f"{type(e).__name__}: {str(e).splitlines()[0] if str(e) else ''}"
        finally:
            if status != "PASS" and driver:
                shot = f"{SCREENSHOT_DIR}/{test.__name__}_{datetime.now():%H%M%S}.png"
                driver.save_screenshot(shot)
                detail += f"\n         스크린샷: {shot}"
            if driver:
                driver.quit()

        results[status] += 1
        print(f"[{status:5}] {test.__doc__}")
        if detail:
            print(f"         → {detail}")

    print(f"\n결과: 통과 {results['PASS']} / 실패 {results['FAIL']} / 에러 {results['ERROR']}"
          f" (총 {len(TESTS)}개)")
