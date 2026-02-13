import asyncio
import logging
import os
import sys
import time
import hashlib
from telethon import TelegramClient, events, errors
from telethon.sessions import StringSession

# ==========================
# CONFIGURATION SECTION
# ==========================

API_ID = 30800275  # <-- replace
API_HASH = "fb908c050c1d8eb1d37e8120567b915f"  # <-- replace

# Username of stock bot (without @)
SOURCE_BOT = "sheinnewproductsbot"

# Your channel username (without @)
TARGET_CHANNEL = "urvi_16"

# Optional: Add your branding text
ADD_BRANDING = False
BRAND_TEXT = "\n\n📊 Powered by Ghost"

# ==========================
# LOGGING SETUP
# ==========================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

# ==========================
# DUPLICATE FILTER SYSTEM
# ==========================

processed_hashes = set()
MAX_CACHE_SIZE = 500

def is_duplicate(message_text):
    if not message_text:
        return False

    msg_hash = hashlib.sha256(message_text.encode()).hexdigest()

    if msg_hash in processed_hashes:
        return True

    processed_hashes.add(msg_hash)

    if len(processed_hashes) > MAX_CACHE_SIZE:
        processed_hashes.pop()

    return False

# ==========================
# TELEGRAM CLIENT
# ==========================

client = TelegramClient("forward_session", API_ID, API_HASH)

# ==========================
# MESSAGE HANDLER
# ==========================

@client.on(events.NewMessage(from_users=SOURCE_BOT))
async def handler(event):
    try:
        message = event.message

        if not message:
            return

        text = message.text or ""

        if is_duplicate(text):
            logging.info("Duplicate message skipped.")
            return

        if ADD_BRANDING and text:
            text += BRAND_TEXT

        if message.media:
            await client.send_file(
                TARGET_CHANNEL,
                file=message.media,
                caption=text if text else None
            )
        else:
            if text:
                await client.send_message(
                    TARGET_CHANNEL,
                    text
                )

        logging.info("Message forwarded successfully.")

    except errors.FloodWaitError as e:
        logging.warning(f"Flood wait: Sleeping {e.seconds} seconds.")
        await asyncio.sleep(e.seconds)

    except Exception as e:
        logging.error(f"Error: {e}")

# ==========================
# AUTO RECONNECT LOOP
# ==========================

async def main():
    while True:
        try:
            logging.info("Starting client...")
            await client.start()
            logging.info("Client started successfully.")
            await client.run_until_disconnected()

        except Exception as e:
            logging.error(f"Disconnected due to error: {e}")
            logging.info("Reconnecting in 5 seconds...")
            await asyncio.sleep(5)

# ==========================
# ENTRY POINT
# ==========================

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Stopped manually.")
        sys.exit()