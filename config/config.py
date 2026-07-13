
import os

from dotenv import load_dotenv


load_dotenv()


class Hosts:
    GUI_FRONTEND = "https://qae-assignment-tau.vercel.app/"
    API = "https://qae-assignment-tau.vercel.app/"


class Config:
    def __init__(self):
        self.env = "qa"
        self.logger_name = "auto_tests"
        self.web_ui_wait_timeout = 10
        self.api_request_timeout = 10
        self.hosts = Hosts
        self.user_id = os.getenv("USER_ID")
        self.headless = os.getenv("HEADLESS", "true").lower() == "true"


config = Config()
