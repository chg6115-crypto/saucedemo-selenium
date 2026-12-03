import time
from selenium.webdriver.support.ui import Select
from pages.base_page import BasePage, DELAY


class InventoryPage(BasePage):
    """상품 목록 화면"""

    TITLE = ".title"
    PRODUCT_LIST = ".inventory_list"
    PRODUCT = ".inventory_item"
    PRODUCT_NAME = ".inventory_item_name"
    PRODUCT_PRICE = ".inventory_item_price"
    SORT_DROPDOWN = ".product_sort_container"

    # 정렬 옵션 값
    SORT_NAME_A_TO_Z = "az"
    SORT_NAME_Z_TO_A = "za"
    SORT_PRICE_LOW_TO_HIGH = "lohi"
    SORT_PRICE_HIGH_TO_LOW = "hilo"

    def title(self):
        return self.find(self.TITLE).text

    def product_count(self):
        self.find(self.PRODUCT_LIST)
        return len(self.find_all(self.PRODUCT))

    def product_names(self):
        self.find(self.PRODUCT_LIST)   # 상품 목록이 뜰 때까지 기다림
        return [e.text for e in self.find_all(self.PRODUCT_NAME)]

    def product_prices(self):
        self.find(self.PRODUCT_LIST)   # 상품 목록이 뜰 때까지 기다림
        return [self.to_price(e.text) for e in self.find_all(self.PRODUCT_PRICE)]

    def sort_by(self, option):
        Select(self.find(self.SORT_DROPDOWN)).select_by_value(option)
        time.sleep(DELAY)

    # 상품 버튼 id는 "add-to-cart-상품이름" 형태 (예: sauce-labs-backpack)
    def add_to_cart(self, product_id):
        self.click(f"#add-to-cart-{product_id}")
        self.find(f"#remove-{product_id}")        # 버튼이 Remove로 바뀔 때까지 기다림

    def remove_from_cart(self, product_id):
        self.click(f"#remove-{product_id}")
        self.find(f"#add-to-cart-{product_id}")   # 버튼이 Add to cart로 돌아올 때까지 기다림

    def remove_button_text(self, product_id):
        return self.find(f"#remove-{product_id}").text
