"""Login page.

PLACEHOLDER LOCATORS — replace with the real ones once the form can be
inspected (DevTools -> right-click the field -> Inspect -> read its id/name).
"""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    USERNAME_INPUT = (By.ID, "username")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "loginButton")

    # An element that only exists once login has succeeded. Used to wait for
    # the landing page instead of guessing with a sleep.
    POST_LOGIN_MARKER = (By.ID, "dashboard")

    def open(self, base_url):
        self.driver.get(base_url)
        return self

    def login(self, username, password):
        # Credentials are typed directly, not echo-back verified: the password
        # field is masked, and reading it back would put it in a traceback.
        self.wait_for_visible(self.USERNAME_INPUT).send_keys(username)
        self.wait_for_visible(self.PASSWORD_INPUT).send_keys(password)
        self.click(self.LOGIN_BUTTON)
        self.wait_for_visible(self.POST_LOGIN_MARKER)
        return self
