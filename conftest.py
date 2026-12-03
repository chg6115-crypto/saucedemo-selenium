"""pytest 공통 설정: 브라우저 준비/정리, 실패 시 스크린샷, 자주 쓰는 시작 상태"""
import os
from datetime import datetime

import pytest
from selenium import webdriver

from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage

RUN_TIME = datetime.now()                                    # 이번 실행 시작 시각
RUN_DIR = os.path.join("reports", f"{RUN_TIME:%Y%m%d_%H%M%S}")  # 예: reports/20261203_153812
SCREENSHOT_DIR = os.path.join(RUN_DIR, "screenshots")


def pytest_addoption(parser):
    parser.addoption("--headless", action="store_true", help="브라우저 창 없이 실행")

@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    """실행마다 시간 폴더를 만들고, 리포트를 그 안에 저장"""
    if not config.option.htmlpath:   # 직접 --html로 경로를 준 경우는 그대로 둠
        os.makedirs(RUN_DIR, exist_ok=True)
        config.option.htmlpath = os.path.join(RUN_DIR, "report.html")


def pytest_html_report_title(report):
    """리포트 안에 표시되는 제목"""
    report.title = f"saucedemo 자동화 테스트 결과 ({RUN_TIME:%Y-%m-%d %H:%M})"

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """각 테스트의 결과(통과/실패)를 기록해두기 → 아래 driver에서 스크린샷 여부 판단"""
    outcome = yield
    report = outcome.get_result()
    setattr(item, "rep_" + report.when, report)


@pytest.fixture
def driver(request):
    """테스트마다 새 크롬을 열고, 끝나면 닫기. 실패했으면 닫기 전에 스크린샷 저장"""
    options = webdriver.ChromeOptions()
    # 로그인 후 뜨는 크롬 "비밀번호 유출" 경고창 끄기
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    if request.config.getoption("--headless"):
        options.add_argument("--headless=new")

    drv = webdriver.Chrome(options=options)
    yield drv  # ← 여기서 테스트 실행

    result = getattr(request.node, "rep_call", None)
    if result and result.failed:
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        path = f"{SCREENSHOT_DIR}/{request.node.name}_{datetime.now():%H%M%S}.png"
        drv.save_screenshot(path)
        print(f"\n스크린샷 저장: {path}")
    drv.quit()


@pytest.fixture
def login_page(driver):
    """시작 상태: 로그인 화면이 열려 있음"""
    page = LoginPage(driver)
    page.open()
    return page


USERS = ["standard_user", "problem_user", "error_user"]


@pytest.fixture(params=USERS)
def inventory_page(login_page, request):
    """시작 상태: USERS의 계정으로 각각 로그인해서 상품 목록 화면에 있음"""
    login_page.login(request.param)
    return InventoryPage(login_page.driver)
