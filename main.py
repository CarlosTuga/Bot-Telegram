import logging
import os

import google.generativeai as genai
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


# --- Command Handlers ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a welcome message when the /start command is issued."""
    await update.message.reply_text(
        "Hello! I am your AI-powered Telegram bot. How can I help you today?\n\n"
        "You can chat with me, or use one of the following commands:\n"
        "/generate_image <prompt> - Generates an image.\n"
        "/translate <lang_code> <text> - Translates text.\n"
        "/sentiment <text> - Analyzes the sentiment of a text."
    )


async def generate_image(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Generates an image based on a text prompt."""
    # Extract the prompt from the command arguments
    prompt = " ".join(context.args)
    if not prompt:
        await update.message.reply_text("Please provide a prompt after the /generate_image command.")
        return

    await update.message.reply_text(f"Generating image for: '{prompt}'... this may take a moment.")
    logger.info(f"Generating image for prompt: {prompt}")

    try:
        # NOTE: As of now, the standard Gemini API via 'google-generativeai' does not
        # directly support text-to-image generation like other specialized models.
        # This implementation uses a standard model and may not produce an actual image.
        # It's included as a placeholder for a future-compatible image generation model.

        # A more appropriate model for actual image generation would be from the 'Imagen' family,
        # which might require a different library or setup (e.g., Vertex AI).

        model = genai.GenerativeModel('gemini-pro') # Using 'gemini-pro' as a placeholder

        # We form a detailed prompt asking the model to generate an image.
        # The response format for images is not standard in gemini-pro, so we handle the text response.
        full_prompt = f"Generate an image of: {prompt}"

        response = await model.generate_content_async(full_prompt)

        # Since gemini-pro returns text, we send the text back.
        # If a future model returns image data (e.g., in response.parts), the code would be like:
        # if response.parts and response.parts[0].inline_data:
        #     image_data = response.parts[0].inline_data.data
        #     await update.message.reply_photo(photo=image_data)
        # else:
        #     await update.message.reply_text("Sorry, I couldn't generate an image. The model did not return image data.")

        await update.message.reply_text(f"The model responded: {response.text}\n\n(Note: This model does not generate images, but here is a description of what it might look like.)")

    except Exception as e:
        logger.error(f"Error generating image with Gemini: {e}")
        await update.message.reply_text("Sorry, I encountered an error while trying to generate the image.")


async def translate_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Translates text to a specified language."""
    # Check if the user provided enough arguments
    if len(context.args) < 2:
        await update.message.reply_text("Usage: /translate <language_code> <text_to_translate>")
        return

    target_language = context.args[0]
    text_to_translate = " ".join(context.args[1:])

    logger.info(f"Translating '{text_to_translate}' to {target_language}")
    await update.message.reply_text(f"Translating to {target_language}...")

    try:
        model = genai.GenerativeModel('gemini-pro')
        prompt = f"Translate the following text to {target_language}: '{text_to_translate}'"

        response = await model.generate_content_async(prompt)

        await update.message.reply_text(response.text)
    except Exception as e:
        logger.error(f"Error translating text with Gemini: {e}")
        await update.message.reply_text("Sorry, I encountered an error during translation.")


async def analyze_sentiment(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Analyzes the sentiment of a given text."""
    text_to_analyze = " ".join(context.args)
    if not text_to_analyze:
        await update.message.reply_text("Usage: /sentiment <text_to_analyze>")
        return

    logger.info(f"Analyzing sentiment for: '{text_to_analyze}'")
    await update.message.reply_text("Analyzing sentiment...")

    try:
        model = genai.GenerativeModel('gemini-pro')
        prompt = (
            "Analyze the sentiment of the following text and classify it as positive, "
            "negative, or neutral. Provide a brief explanation for your classification. "
            f"Text: '{text_to_analyze}'"
        )

        response = await model.generate_content_async(prompt)

        await update.message.reply_text(response.text)
    except Exception as e:
        logger.error(f"Error analyzing sentiment with Gemini: {e}")
        await update.message.reply_text("Sorry, I encountered an error during sentiment analysis.")


# --- Message Handler ---
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handles regular text messages for chatbot functionality."""
    user_text = update.message.text
    logger.info(f"User message: {user_text}")

    try:
        # Initialize the Gemini model
        model = genai.GenerativeModel('gemini-pro')
        # Generate content
        response = await model.generate_content_async(user_text)

        # Send the response back to the user
        await update.message.reply_text(response.text)
    except Exception as e:
        logger.error(f"Error generating response from Gemini: {e}")
        await update.message.reply_text("Sorry, I encountered an error while processing your request.")


def main() -> None:
    """Start the bot."""
    # Load environment variables from .env file
    load_dotenv()

    # Get the API keys from the environment variables
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    google_api_key = os.getenv("GOOGLE_API_KEY")

    if not token:
        logger.error("TELEGRAM_BOT_TOKEN not found in environment variables.")
        return
    if not google_api_key:
        logger.error("GOOGLE_API_KEY not found in environment variables.")
        return

    # Configure the Gemini API
    genai.configure(api_key=google_api_key)

    # Create the Application and pass it your bot's token.
    application = Application.builder().token(token).build()

    # Add command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("generate_image", generate_image))
    application.add_handler(CommandHandler("translate", translate_text))
    application.add_handler(CommandHandler("sentiment", analyze_sentiment))

    # Add message handler for chatbot functionality
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Run the bot until the user presses Ctrl-C
    logger.info("Starting bot...")
    application.run_polling()


if __name__ == "__main__":
    main()
