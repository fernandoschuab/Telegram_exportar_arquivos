from telethon import TelegramClient
import os
api_id = int(os.getenv("API_ID"))
api_hash = os.getenv("API_HASH")

with TelegramClient("user", api_id, api_hash) as client:
    print("Login concluído com sucesso")
