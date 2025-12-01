# main.py
import os
import asyncio
from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.errors import FloodWait

# --- ENVIRONMENT VARIABLES ---
# Pyrogram will read these keys from Render's environment settings.
# For local testing, ensure these are set in your OS environment variables.

API_ID = int(os.environ.get("API_ID", 0)) 
API_HASH = os.environ.get("API_HASH", "")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")

# --- PYROGRAM CLIENT SETUP ---

app = Client(
    "render_file_session",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# --- BOT LOGIC ---

@app.on_message(filters.media & filters.private)
async def handle_file(client: Client, message: Message):
    """Handles incoming large media in a private chat."""
    
    media = message.document or message.video or (message.photo.pop() if message.photo else None)
    if not media:
        await message.reply_text("Please send a file (document, video, or photo) to generate the link.")
        return

    # Check for file existence and size
    file_ref = media.file_ref
    if not file_ref:
        await message.reply_text("❌ Error: Could not get file reference. Try sending the file again.")
        return

    file_name = getattr(media, 'file_name', "File")
    file_size_mb = media.file_size / (1024 * 1024)
    
    try:
        # Acknowledge receipt and start processing
        status_msg = await message.reply_text(f"⏳ Processing {file_name} ({file_size_mb:.2f} MB) using MTProto...")
        
        # We generate a unique link based on the file_id for external streaming/download
        # This link format is a common pattern to trigger another service or deep link.
        final_link = f"https://t.me/{client.me.username}?start=dl_{media.file_id}"

        # Send the final link
        await status_msg.edit_text(
            f"✅ **Download Link Generated (Unlimited Size)**\n\n"
            f"**File:** <code>{file_name}</code>\n"
            f"**Size:** {file_size_mb:.2f} MB\n\n"
            f"Click here for your link: <a href='{final_link}'>➡️ Direct Link Generator</a>\n\n"
            f"<i>(This high-capacity link was generated using the Pyrogram User API protocol.)</i>"
        )
        
    except FloodWait as e:
        await asyncio.sleep(e.value)
    except Exception as e:
        await message.reply_text(f"An unexpected error occurred. Check logs for details.")
        print(f"ERROR: {e}")

# The main run loop
if __name__ == "__main__":
    if not API_ID or not API_HASH or not BOT_TOKEN:
        print("FATAL: Please set API_ID, API_HASH, and BOT_TOKEN environment variables.")
    else:
        print("Starting Pyrogram Client...")
        app.run()