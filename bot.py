import os
import sys
import logging
import hashlib
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# 1. Setup Logging for Render Logs
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", 
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# 2. Grab Token From Render Environment Variables
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not TOKEN:
    logger.error("CRITICAL ERROR: TELEGRAM_BOT_TOKEN environment variable is missing!")
    sys.exit("Missing TELEGRAM_BOT_TOKEN. Exiting process.")

# Keyboard layout for easy navigation
MAIN_KEYBOARD = [["/help", "/time"], ["/upper", "/lower"]]
REPLY_MARKUP = ReplyKeyboardMarkup(MAIN_KEYBOARD, resize_keyboard=True)

# 3. Core Bot Functions
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles the /start command."""
    welcome_text = (
        "👋 **Welcome to DevPulse Utility Bot!**\n\n"
        "I am an isolated utility bot running entirely on a background worker. "
        "No external APIs, no tracking, pure processing.\n\n"
        "💡 **What I can do:**\n"
        "• Send text to convert it to SHA-256 or uppercase/lowercase.\n"
        "• Use `/time` to get current UNIX and UTC timestamps.\n"
        "• Use `/help` to see exact input formatting."
    )
    await update.message.reply_text(welcome_text, parse_mode="Markdown", reply_markup=REPLY_MARKUP)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles the /help command."""
    help_text = (
        "🛠️ **Available On-Board Tools:**\n\n"
        "⚡ *Commands:*\n"
        "• `/time` — Returns clean current UTC time and UNIX timestamps.\n"
        "• `/upper <text>` — Force strings to UPPERCASE.\n"
        "• `/lower <text>` — Force strings to lowercase.\n\n"
        "📝 *Text Transformations:*\n"
        "Simply send me any normal message text without a command, and I will generate a secure **SHA-256 Hash** of that string instantly."
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")

async def time_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles the /time command using internal system time."""
    now = datetime.utcnow()
    unix_time = int(now.timestamp())
    time_text = (
        "🕒 **System Time Module**\n\n"
        f"• **UTC Iso:** `{now.isoformat()}Z`\n"
        f"• **Readable:** `{now.strftime('%Y-%m-%d %H:%M:%S')} UTC`\n"
        f"• **UNIX Epoch:** `{unix_time}`"
    )
    await update.message.reply_text(time_text, parse_mode="Markdown")

async def upper_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Converts arguments to uppercase."""
    user_text = " ".join(context.args)
    if not user_text:
        await update.message.reply_text("⚠️ Please provide text. Example: `/upper hello world`", parse_mode="Markdown")
        return
    await update.message.reply_text(f"```\n{user_text.upper()}\n```", parse_mode="Markdown")

async def lower_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Converts arguments to lowercase."""
    user_text = " ".join(context.args)
    if not user_text:
        await update.message.reply_text("⚠️ Please provide text. Example: `/lower HELLO WORLD`", parse_mode="Markdown")
        return
    await update.message.reply_text(f"```\n{user_text.lower()}\n```", parse_mode="Markdown")

async def handle_text_transform(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Default text handler. Fallback to SHA-256 calculation."""
    raw_text = update.message.text
    # Calculate SHA-256 Hash natively
    sha256_hash = hashlib.sha256(raw_text.encode('utf-8')).hexdigest()
    
    response = (
        "🧮 **On-Device String Analytics:**\n\n"
        f"• **Raw Length:** `{len(raw_text)}` characters\n"
        f"• **SHA-256 Hash:**\n`{sha256_hash}`"
    )
    await update.message.reply_text(response, parse_mode="Markdown")

def main():
    """Starts the long-polling engine."""
    logger.info("Initializing bot application...")
    
    # Build the application
    app = Application.builder().token(TOKEN).build()
    
    # Register command handlers
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("time", time_command))
    app.add_handler(CommandHandler("upper", upper_command))
    app.add_handler(CommandHandler("lower", lower_command))
    
    # Register message handler for any text non-command
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_transform))
    
    logger.info("Starting background worker polling. Bot is online.")
    
    # drop_pending_updates prevents the bot from crashing/spamming due to backlog commands sent when it was offline
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
