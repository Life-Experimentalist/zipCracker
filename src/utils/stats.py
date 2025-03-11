import time
from dataclasses import dataclass


@dataclass
class AttackStats:
    start_time: float = 0
    passwords_tried: int = 0
    current_length: int = 0
    current_password: str = ""
    attack_type: str = ""

    def start(self, attack_type):
        self.start_time = time.time()
        self.attack_type = attack_type

    def update(self, passwords_tried, current_length=0, current_password=""):
        self.passwords_tried = passwords_tried
        self.current_length = int(current_length) if current_length else 0
        self.current_password = current_password

    def get_summary(self):
        elapsed = time.time() - self.start_time
        rate = self.passwords_tried / elapsed if elapsed > 0 else 0
        return {
            "attack_type": self.attack_type,
            "elapsed_time": f"{elapsed:.2f}s",
            "passwords_tried": self.passwords_tried,
            "password_rate": f"{rate:.0f} p/s",
            "last_length": self.current_length,
            "last_password": self.current_password,
        }
