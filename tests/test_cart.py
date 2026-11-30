"""장바구니"""
from pages.cart_page import CartPage

BACKPACK = "sauce-labs-backpack"
BIKE_LIGHT = "sauce-labs-bike-light"


def test_tc10_add_to_cart(inventory_page):
    """TC10. 상품 담기 시 장바구니 숫자 1, 버튼이 Remove로 변경"""
    inventory_page.add_to_cart(BACKPACK)
    assert inventory_page.cart_count() == 1, f"장바구니 숫자 이상: {inventory_page.cart_count()}"
    assert inventory_page.remove_button_text(BACKPACK) == "Remove", "버튼이 Remove로 안 바뀜"


def test_tc11_remove_from_cart(inventory_page):
    """TC11. 담았던 상품을 빼면 장바구니 숫자 사라짐"""
    inventory_page.add_to_cart(BACKPACK)
    inventory_page.remove_from_cart(BACKPACK)
    assert inventory_page.cart_count() == 0, f"장바구니가 비워지지 않음: {inventory_page.cart_count()}"


def test_tc12_cart_shows_added_items(inventory_page):
    """TC12. 장바구니 페이지에 담은 상품들이 그대로 보임"""
    inventory_page.add_to_cart(BACKPACK)
    inventory_page.add_to_cart(BIKE_LIGHT)
    inventory_page.go_to_cart()
    names = sorted(CartPage(inventory_page.driver).item_names())
    expected = sorted(["Sauce Labs Backpack", "Sauce Labs Bike Light"])
    assert names == expected, f"장바구니 상품 다름: {names}"
