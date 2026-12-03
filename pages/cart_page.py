from pages.base_page import BasePage


class CartPage(BasePage):
    """장바구니 화면"""

    CART_LIST = ".cart_list"
    ITEM_NAME = ".cart_item .inventory_item_name"
    CHECKOUT_BUTTON = "#checkout"

    def item_names(self):
        # 장바구니 화면이 뜰 때까지 기다린 뒤 읽기
        # (화면 전환 직후 바로 읽으면 이전 화면에서 찾아 빈 목록이 나옴)
        self.find(self.CART_LIST)
        return [e.text for e in self.find_all(self.ITEM_NAME)]

    def checkout(self):
        self.click(self.CHECKOUT_BUTTON)
