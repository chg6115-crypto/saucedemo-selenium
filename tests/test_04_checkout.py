"""결제"""
import pytest
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage


@pytest.fixture
def checkout_page(inventory_page):
    """시작 상태: 상품 2개를 담고 결제 정보 입력 화면에 있음"""
    inventory_page.add_to_cart("sauce-labs-backpack")
    inventory_page.add_to_cart("sauce-labs-bike-light")
    inventory_page.go_to_cart()
    CartPage(inventory_page.driver).checkout()
    return CheckoutPage(inventory_page.driver)


def test_tc13_checkout_complete(checkout_page):
    """TC13. 배송 정보 입력 후 결제 완료 메시지 노출"""
    checkout_page.fill_info("Test", "User", "12345")
    checkout_page.finish()
    assert checkout_page.complete_message() == "Thank you for your order!", "완료 문구 다름"
    assert checkout_page.cart_count() == 0, "결제 후 장바구니가 비워지지 않음"


def test_tc14_checkout_empty_first_name(checkout_page):
    """TC14. 이름 미입력 시 이름 필수 안내 노출"""
    checkout_page.fill_info(last_name="User", postal_code="12345")
    assert "First Name is required" in checkout_page.error_text(), f"에러 문구 다름: {checkout_page.error_text()}"


def test_tc15_checkout_total_price(checkout_page):
    """TC15. 결제 요약의 상품 합계가 담은 상품 가격의 합과 일치"""
    checkout_page.fill_info("Test", "User", "12345")
    prices = checkout_page.item_prices()
    subtotal, tax, total = checkout_page.subtotal(), checkout_page.tax(), checkout_page.total()
    assert round(sum(prices), 2) == subtotal, f"상품 합계 불일치: {prices} vs {subtotal}"
    assert round(subtotal + tax, 2) == total, f"총액 불일치: {subtotal} + {tax} vs {total}"
