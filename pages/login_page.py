from pages.base_page import BasePage

DEFAULT_PASSWORD = "secret_sauce"


class LoginPage(BasePage):
    """로그인 화면"""

    USERNAME = "#user-name"
    PASSWORD = "#password"
    LOGIN_BUTTON = "#login-button"

    def enter_username(self, username):
        self.type_text(self.USERNAME, username)

    def enter_password(self, password):
        self.type_text(self.PASSWORD, password)

    def click_login(self):
        self.click(self.LOGIN_BUTTON)

    def login(self, username, password=DEFAULT_PASSWORD):
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    def is_displayed(self):
        return self.find(self.LOGIN_BUTTON).is_displayed()
