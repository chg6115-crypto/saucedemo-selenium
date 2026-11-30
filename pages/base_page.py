import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

DELAY = 0.5    # 동작 사이 대기(초). 눈으로 볼 필요 없으면 0
TIMEOUT = 10   # 요소를 기다리는 최대 시간(초)


class BasePage:
    """모든 화면이 공통으로 쓰는 기능 (요소 찾기, 클릭, 입력, 상단 메뉴, 장바구니 아이콘)"""

    BASE_URL = "https://www.saucedemo.com"

    # 여러 화면에 공통으로 있는 요소
    ERROR_MESSAGE = '[data-test="error"]'
    CART_BADGE = ".shopping_cart_badge"
    CART_LINK = ".shopping_cart_link"
    MENU_BUTTON = "#react-burger-menu-btn"
    LOGOUT_LINK = "#logout_sidebar_link"

    def __init__(self, driver):
        self.driver = driver

    # ---------- 기본 동작 ----------

    def open(self, path=""):
        self.driver.get(self.BASE_URL + path)
        time.sleep(DELAY)

    def find(self, selector):
        """요소가 화면에 보일 때까지 기다렸다가 찾기"""
        return WebDriverWait(self.driver, TIMEOUT).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, selector)))

    def find_all(self, selector):
        return self.driver.find_elements(By.CSS_SELECTOR, selector)

    def click(self, selector):
        WebDriverWait(self.driver, TIMEOUT).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))).click()
        time.sleep(DELAY)

    def type_text(self, selector, text):
        self.find(selector).send_keys(text)
        time.sleep(DELAY)

    @property
    def current_url(self):
        return self.driver.current_url

    # ---------- 공통 화면 요소 ----------

    def error_text(self):
        return self.find(self.ERROR_MESSAGE).text

    def cart_count(self):
        """장바구니 아이콘 숫자. 배지가 없으면 0"""
        badges = self.find_all(self.CART_BADGE)
        return int(badges[0].text) if badges else 0

    def go_to_cart(self):
        self.click(self.CART_LINK)

    def logout(self):
        self.click(self.MENU_BUTTON)
        link = self.find(self.LOGOUT_LINK)
        # 메뉴가 슬라이드로 열리는 동안엔 링크 위치가 계속 바뀜 → 멈출 때까지 기다렸다가 클릭
        WebDriverWait(self.driver, TIMEOUT).until(lambda d: self._stopped_moving(link))
        link.click()
        time.sleep(DELAY)

    @staticmethod
    def _stopped_moving(element):
        before = element.location
        time.sleep(0.1)
        return element.location == before

    @staticmethod
    def to_price(text):
        """'$29.99' 또는 'Item total: $29.99' → 29.99"""
        return float(text.split("$")[1])