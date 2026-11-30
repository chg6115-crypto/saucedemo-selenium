from pages.base_page import BasePage


class CartPage(BasePage):
    """장바구니 화면"""

    ITEM_NAME = ".cart_item .inventory_item_name"
    CHECKOUT_BUTTON = "#checkout"

    def item_names(self):
        return [e.text for e in self.find_all(self.ITEM_NAME)]

    def checkout(self):
        self.click(self.CHECKOUT_BUTTON)
