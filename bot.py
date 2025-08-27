import os
import logging
import asyncio
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai

# Load environment variables from .env file
load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Basic logging setup
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- Gemini AI Configuration ---
try:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-pro')
    logger.info("Google Gemini configured successfully.")
except Exception as e:
    logger.error(f"Failed to configure Gemini: {e}")
    model = None

# --- Command Handlers ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a welcome message when the /start command is issued."""
    welcome_text = (
        "Olá! Eu sou seu bot com IA, integrado com o Google Gemini.\n\n"
        "Basta me enviar uma mensagem e eu responderei. \n\n"
        "Aqui estão os outros comandos que você pode usar no futuro:\n"
        "*/image <descrição>* - Para gerar uma imagem (ainda não implementado).\n"
        "*/translate <lang> <texto>* - Para traduzir uma mensagem (ainda não implementado).\n"
        "*/sentiment <texto>* - Para analisar o sentimento de um texto (ainda não implementado)."
    )
    await update.message.reply_text(welcome_text)

# --- Message Handler ---

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handles incoming text messages and uses Gemini for conversation."""
    user_message = update.message.text
    user_id = update.effective_user.id
    logger.info(f"Received message from user {user_id}: '{user_message}'")

    if not model:
        await update.message.reply_text("Desculpe, a IA não está configurada corretamente. Verifique a chave da API do Gemini.")
        return

    try:
        # Show a "typing..." status in Telegram
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action='typing')

        # Use asyncio.to_thread to run the synchronous Gemini API call in a separate thread
        response = await asyncio.to_thread(model.generate_content, user_message)

        await update.message.reply_text(response.text)
        logger.info(f"Sent Gemini response to user {user_id}.")
    except Exception as e:
        logger.error(f"Error generating response from Gemini for user {user_id}: {e}")
        await update.message.reply_text("Desculpe, ocorreu um erro ao tentar falar com a IA.")

# --- Main Bot Logic ---

def main() -> None:
    """Initializes and runs the Telegram bot."""
    if not TELEGRAM_BOT_TOKEN:
        logger.critical("TELEGRAM_BOT_TOKEN not found. Please add it to your .env file.")
        return

    application = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    logger.info("Bot is starting...")
    # Run the bot until Ctrl-C is pressed
    application.run_polling()

if __name__ == '__main__':
    main()
