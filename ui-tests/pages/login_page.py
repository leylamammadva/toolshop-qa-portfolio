from .base import BasePage


class LoginPage(BasePage):
    path = "/auth/login"

    def sign_in(self, email: str, password: str):
        self.by_test("email").fill(email)
        self.by_test("password").fill(password)
        self.by_test("login-submit").click()

    @property
    def error(self):
        return self.by_test("login-error")
