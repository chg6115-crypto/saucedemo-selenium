"""상품 목록"""


def test_tc07_product_count(inventory_page):
    """TC07. 상품 목록에 상품 6개 노출"""
    count = inventory_page.product_count()
    assert count == 6, f"상품 개수 이상: {count}개"


def test_tc08_sort_price_low_to_high(inventory_page):
    """TC08. 가격 낮은순 정렬 시 가격이 오름차순"""
    inventory_page.sort_by(inventory_page.SORT_PRICE_LOW_TO_HIGH)
    prices = inventory_page.product_prices()
    assert prices == sorted(prices), f"정렬 안 됨: {prices}"


def test_tc09_sort_name_z_to_a(inventory_page):
    """TC09. 이름 Z→A 정렬 시 이름이 역순"""
    inventory_page.sort_by(inventory_page.SORT_NAME_Z_TO_A)
    names = inventory_page.product_names()
    assert names == sorted(names, reverse=True), f"정렬 안 됨: {names}"
