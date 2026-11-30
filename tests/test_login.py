"""로그인 / 로그아웃"""
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage


def test_tc01_login_success(login_page):
    """TC01. 정상 계정으로 로그인하면 상품 목록 페이지로 이동"""
    login_page.login("standard_user")
    inventory = InventoryPage(login_page.driver)
    assert "inventory" in inventory.current_url, f"주소 이상: {inventory.current_url}"
    assert inventory.title() == "Products", "페이지 제목이 Products가 아님"


def test_tc02_login_wrong_password(login_page):
    """TC02. 잘못된 비밀번호 입력 시 에러 메시지 노출"""
    login_page.login("standard_user", "wrong_password")
    assert "do not match" in login_page.error_text(), f"에러 문구 다름: {login_page.error_text()}"
    assert "inventory" not in login_page.current_url, "틀린 비번인데 로그인됨"


def test_tc03_login_locked_user(login_page):
    """TC03. 잠긴 계정으로 로그인 시 잠김 안내 노출"""
    login_page.login("locked_out_user")
    assert "locked out" in login_page.error_text(), f"에러 문구 다름: {login_page.error_text()}"


def test_tc04_login_empty_username(login_page):
    """TC04. 아이디 미입력 시 아이디 필수 안내 노출"""
    login_page.enter_password("secret_sauce")
    login_page.click_login()
    assert "Username is required" in login_page.error_text(), f"에러 문구 다름: {login_page.error_text()}"


def test_tc05_login_empty_password(login_page):
    """TC05. 비밀번호 미입력 시 비밀번호 필수 안내 노출"""
    login_page.enter_username("standard_user")
    login_page.click_login()
    assert "Password is required" in login_page.error_text(), f"에러 문구 다름: {login_page.error_text()}"


def test_tc06_access_without_login(driver):
    """TC06. 로그인 없이 상품 페이지 주소로 직접 접근하면 차단"""
    page = LoginPage(driver)
    page.open("/inventory.html")
    assert "inventory" not in page.current_url, "로그인 없이 접근됨"
    assert "when you are logged in" in page.error_text(), f"에러 문구 다름: {page.error_text()}"


def test_tc16_logout(inventory_page):
    """TC16. 로그아웃 시 로그인 페이지로 이동"""
    inventory_page.logout()
    login = LoginPage(inventory_page.driver)
    assert login.is_displayed(), "로그인 페이지가 아님"
    assert "inventory" not in login.current_url, f"주소 이상: {login.current_url}"
