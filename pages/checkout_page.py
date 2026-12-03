from pages.base_page import BasePage


class CheckoutPage(BasePage):
    """결제 화면 (배송 정보 입력 → 결제 요약 → 완료)"""

    # 1단계: 배송 정보
    FIRST_NAME = "#first-name"
    LAST_NAME = "#last-name"
    POSTAL_CODE = "#postal-code"
    CONTINUE_BUTTON = "#continue"

    # 2단계: 결제 요약
    ITEM_PRICE = ".cart_item .inventory_item_price"
    SUBTOTAL = ".summary_subtotal_label"
    TAX = ".summary_tax_label"
    TOTAL = ".summary_total_label"
    FINISH_BUTTON = "#finish"

    # 3단계: 완료
    COMPLETE_HEADER = ".complete-header"

    def fill_info(self, first_name="", last_name="", postal_code=""):
        """빈 값("")으로 둔 칸은 입력하지 않음"""
        if first_name:
            self.type_text(self.FIRST_NAME, first_name)
        if last_name:
            self.type_text(self.LAST_NAME, last_name)
        if postal_code:
            self.type_text(self.POSTAL_CODE, postal_code)
        self.click(self.CONTINUE_BUTTON)

    def item_prices(self):
        self.find(self.SUBTOTAL)   # 결제 요약 화면이 뜰 때까지 기다림
        return [self.to_price(e.text) for e in self.find_all(self.ITEM_PRICE)]

    def subtotal(self):
        return self.to_price(self.find(self.SUBTOTAL).text)

    def tax(self):
        return self.to_price(self.find(self.TAX).text)

    def total(self):
        return self.to_price(self.find(self.TOTAL).text)

    def finish(self):
        self.click(self.FINISH_BUTTON)

    def complete_message(self):
        return self.find(self.COMPLETE_HEADER).text
