import json
import os

SETTINGS_FILE = "settings.json"
DEFAULT = {
    "memory": "auto",
    "fullscreen": False,
    "auto_login": False,
    "auto_login_ip": True,
    "discord_rpc": True,
    "username": "",
    "uuid": "",
    "access_token": "",
    "last_ip": "",
    "install_path": "C:\\gcl"
}

class Config:
    def __init__(self):
        self.data = DEFAULT.copy()
        self.load()

    def load(self):
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r") as f:
                self.data.update(json.load(f))

    def save(self):
        with open(SETTINGS_FILE, "w") as f:
            json.dump(self.data, f, indent=4)

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value):
        self.data[key] = value
        self.save()