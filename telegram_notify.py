"""Telegram notifications for amarnexus (new order, contact, subscribe, signup).

Token/chat id come from environment only (VPS .env):
  TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
Sending is fire-and-forget in a thread; failures never break the request.
"""
import os
import threading
import urllib.parse
import urllib.request


def _send(text):
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    chat_id = os.environ.get('TELEGRAM_CHAT_ID', '').strip()
    if not token or not chat_id:
        return
    try:
        data = urllib.parse.urlencode({
            'chat_id': chat_id,
            'text': text[:4000],
            'disable_web_page_preview': 'true',
        }).encode()
        req = urllib.request.Request(
            f'https://api.telegram.org/bot{token}/sendMessage', data=data)
        urllib.request.urlopen(req, timeout=8).read()
    except Exception:
        pass


def notify_telegram(text):
    threading.Thread(target=_send, args=(text,), daemon=True).start()
