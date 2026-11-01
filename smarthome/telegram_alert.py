"""Telegram alerts. Credentials are read from environment variables only:
TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID. Without them the notifier runs in
dry-run mode and just records the messages it would have sent."""
import os
from datetime import datetime, timedelta


class TelegramNotifier:
    def __init__(self, token=None, chat_id=None, cooldown_min=60, sender=None):
        self.token = token or os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = chat_id or os.getenv("TELEGRAM_CHAT_ID")
        self.cooldown = timedelta(minutes=cooldown_min)
        self.dry_run = not (self.token and self.chat_id)
        self._sender = sender              # injectable for tests
        self._last = {}
        self.sent = []                     # log of messages (also in dry-run)

    @staticmethod
    def format(r, code):
        return (f"ALERT [{code}] room={r['room']} device={r['device_id']} "
                f"T={r['temperature_C']}C H={r['humidity_pct']}% at {r['timestamp']}")

    def notify(self, r):
        """Send one message per alert type, at most once per cooldown window."""
        ts = datetime.fromisoformat(str(r["timestamp"]))
        sent_now = []
        for code in r["alerts"] + r["faults"]:
            last = self._last.get(code)
            if last is None or ts - last >= self.cooldown:
                self._last[code] = ts
                msg = self.format(r, code)
                self._deliver(msg)
                sent_now.append(msg)
        return sent_now

    def _deliver(self, text):
        self.sent.append(text)
        if self._sender:
            self._sender(text)
        elif not self.dry_run:
            import requests
            requests.post(
                f"https://api.telegram.org/bot{self.token}/sendMessage",
                data={"chat_id": self.chat_id, "text": text}, timeout=10)
