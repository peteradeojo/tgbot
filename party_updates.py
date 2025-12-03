import os, logging
from sys import argv
from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, User
from telegram.ext import filters, ApplicationBuilder, ContextTypes, CommandHandler, ConversationHandler, MessageHandler
from datetime import datetime

from database import Database

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

logger = logging.getLogger(__name__)

HELP_MESSAGE = '''
Welcome to Party updates.

Use the following commands to get around:
/start - Register your account to start using the bot
/help - See this help message
/search - Search for Events happening around you
/newevent - create an event 
/events - see your upcoming events
/edit - edit your event
/delete - delete your event
'''

database: Database

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.debug("START received")
    user = update.effective_user
    if user is None:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="Welcome to Party updates!")
        return
    
    database_user = database.readone(f"SELECT * FROM users WHERE username='{user.username}'")
    if database_user is None:
        database.insertone("INSERT INTO users (username, userId, createdAt) VALUES (?, ?, ?)", (user.username, user.id, datetime.now()))
    await context.bot.send_message(chat_id=update.effective_chat.id, text="Welcome to Party updates!")
    
async def help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(chat_id=update.effective_chat.id, text=HELP_MESSAGE)
    return

async def newevent(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    pass

async def cancel(update, ctx):
    return ConversationHandler.END


def run_bot() -> None:
    token = os.environ.get("BOT_TOKEN")
    if token is None:
        print("You need to add a BOT_TOKEN environment variable.")
        exit(1)
    
    app = ApplicationBuilder().token(token).build()
    
    start_command = CommandHandler("start", start)
    
    app.add_handler(start_command)
    app.add_handler(CommandHandler("help", help))
    
    app.add_handler(ConversationHandler(
        entry_points=[CommandHandler("newevent", newevent)],
        states={},
        fallbacks=[CommandHandler('cancel', cancel)]
    ))
    
    app.run_polling(0.5)

if __name__ == "__main__":
    load_dotenv()
    database = Database()
    
    run_bot()