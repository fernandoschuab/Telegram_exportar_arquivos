import os
import sys
from datetime import datetime, timezone
from telethon import TelegramClient
from telethon.tl.types import DocumentAttributeFilename

# ==============================
# Variáveis de ambiente
# ==============================

api_id = int(os.getenv("API_ID"))
api_hash = os.getenv("API_HASH")
bot_username = os.getenv("BOT_USERNAME")  # ex: @meubot

start_date = os.getenv("START_DATE")  # YYYY-MM-DD (opcional)
end_date = os.getenv("END_DATE")      # YYYY-MM-DD (opcional)

# ==============================
# Datas (opcionais)
# ==============================

def parse_date(date_str):
    if not date_str:
        return None
    return datetime.fromisoformat(date_str).replace(tzinfo=timezone.utc)

start_date = parse_date(start_date)
end_date = parse_date(end_date)

# ==============================
# Diretórios / arquivos
# ==============================

BASE_DIR = f"output/zips/{bot_username.replace('@', '')}"
IDS_FILE = f"{BASE_DIR}/downloaded_ids.txt"

os.makedirs(BASE_DIR, exist_ok=True)

# ==============================
# Cliente Telegram
# ==============================

client = TelegramClient(
    "session/user",
    api_id,
    api_hash,
    connection_retries=10,
    retry_delay=5,
    request_retries=10,
    timeout=1000,
)

# ==============================
# Utilitários
# ==============================

def is_zip(msg):
    if not msg.document:
        return False

    for attr in msg.document.attributes:
        if isinstance(attr, DocumentAttributeFilename):
            return attr.file_name.lower().endswith(".zip")
    return False

def load_downloaded_ids():
    if not os.path.exists(IDS_FILE):
        return set()
    with open(IDS_FILE, "r") as f:
        return set(line.strip() for line in f if line.strip())

def save_downloaded_id(msg_id):
    with open(IDS_FILE, "a") as f:
        f.write(str(msg_id) + "\n")


# ==============================
# Funções de progresso com Barra
# ==============================

def barra(percent, tamanho=20):
    """Gera barra gráfica estilo [████░░░░]"""
    cheios = int(percent * tamanho)
    vazios = tamanho - cheios
    return f"[{'█' * cheios}{'░' * vazios}] {int(percent * 100)}%"


def show_progress_factory(current_index, total_new, already_downloaded_count, total_all):
    """
    current_index → posição do arquivo atual dentro dos novos
    """
    def show_progress(current, total_bytes):
        if not total_bytes:
            return

        file_percent = current / total_bytes
        completed_before = already_downloaded_count + (current_index - 1)
        general_percent = (completed_before + file_percent) / total_all

        sys.stdout.write(
            "\r"
            f"Geral:  {barra(general_percent)} "
            f"| Arquivo: {barra(file_percent)} "
            f"({current/1024/1024:.2f}MB / {total_bytes/1024/1024:.2f}MB)"
        )
        sys.stdout.flush()

    return show_progress


# ==============================
# Execução principal
# ==============================

async def main():
    print(f" Buscando ZIPs do bot {bot_username}")

    downloaded_ids = load_downloaded_ids()
    entity = await client.get_entity(bot_username)

    all_zip_messages = []
    zips_para_baixar = []

    async for msg in client.iter_messages(entity):
        if not is_zip(msg):
            continue

        if msg.date:
            msg_date = msg.date.astimezone(timezone.utc)

            if start_date and msg_date < start_date:
                continue
            if end_date and msg_date > end_date:
                continue

        all_zip_messages.append(msg)

        if str(msg.id) not in downloaded_ids:
            zips_para_baixar.append(msg)

    total_all = len(all_zip_messages)
    total_new = len(zips_para_baixar)
    already = total_all - total_new

    print(f"\nTotal ZIPs encontrados: {total_all}")
    print(f"Já baixados: {already}")
    print(f"Faltando baixar: {total_new}\n")

    if total_new == 0:
        print("Nada novo para baixar.")
        return

    # ==========================
    # Download sequencial com barras
    # ==========================

    for index, msg in enumerate(zips_para_baixar, start=1):

        print(f"\n➡️ Iniciando download msg_id={msg.id}")

        file_path = await msg.download_media(
            file=BASE_DIR,
            progress_callback=show_progress_factory(
                current_index=index,
                total_new=total_new,
                already_downloaded_count=already,
                total_all=total_all
            )
        )

        print()  # quebra linha final da barra

        if not file_path:
            print("❌ Erro no download")
            continue

        save_downloaded_id(msg.id)
        already += 1
        print(f"✅ ZIP salvo: {file_path}")

    print("\n Finalizado!")


# ==============================
# Start
# ==============================

with client:
    client.loop.run_until_complete(main())
