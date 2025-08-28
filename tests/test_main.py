import unittest
from unittest.mock import MagicMock, AsyncMock, patch
import os
import sys
import asyncio

# Add the parent directory to the path so we can import 'main'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Since the main script configures genai, we need to handle that for testing
# We can mock the configure call
with patch('main.genai.configure') as mock_configure:
    from main import start, generate_image, translate_text, analyze_sentiment, handle_message

class TestBotHandlers(unittest.IsolatedAsyncioTestCase):

    async def test_start_command(self):
        """Test the /start command handler."""
        update = MagicMock()
        update.message = MagicMock()
        update.message.reply_text = AsyncMock()

        await start(update, None)

        update.message.reply_text.assert_called_once()
        call_args = update.message.reply_text.call_args[0][0]
        self.assertIn("Hello! I am your AI-powered Telegram bot.", call_args)

    @patch('main.genai.GenerativeModel')
    async def test_generate_image_with_prompt(self, MockGenerativeModel):
        """Test the /generate_image command with a prompt."""
        mock_gemini_response = MagicMock()
        mock_gemini_response.text = "A beautiful landscape."

        mock_model_instance = MockGenerativeModel.return_value
        mock_model_instance.generate_content_async = AsyncMock(return_value=mock_gemini_response)

        update = MagicMock()
        update.message = MagicMock()
        update.message.reply_text = AsyncMock()

        context = MagicMock()
        context.args = ["a", "beautiful", "landscape"]

        await generate_image(update, context)

        update.message.reply_text.assert_any_call("Generating image for: 'a beautiful landscape'... this may take a moment.")
        mock_model_instance.generate_content_async.assert_called_once_with("Generate an image of: a beautiful landscape")
        update.message.reply_text.assert_called_with(f"The model responded: {mock_gemini_response.text}\n\n(Note: This model does not generate images, but here is a description of what it might look like.)")

    async def test_generate_image_no_prompt(self):
        """Test the /generate_image command with no prompt."""
        update = MagicMock()
        update.message = MagicMock()
        update.message.reply_text = AsyncMock()

        context = MagicMock()
        context.args = []

        await generate_image(update, context)

        update.message.reply_text.assert_called_once_with("Please provide a prompt after the /generate_image command.")

    @patch('main.genai.GenerativeModel')
    async def test_translate_text_success(self, MockGenerativeModel):
        """Test the /translate command with valid input."""
        mock_gemini_response = MagicMock()
        mock_gemini_response.text = "Hello world"

        mock_model_instance = MockGenerativeModel.return_value
        mock_model_instance.generate_content_async = AsyncMock(return_value=mock_gemini_response)

        update = MagicMock()
        update.message = MagicMock()
        update.message.reply_text = AsyncMock()

        context = MagicMock()
        context.args = ["en", "Hola", "mundo"]

        await translate_text(update, context)

        mock_model_instance.generate_content_async.assert_called_once_with("Translate the following text to en: 'Hola mundo'")
        update.message.reply_text.assert_called_with("Hello world")

    async def test_translate_text_no_args(self):
        """Test the /translate command with insufficient arguments."""
        update = MagicMock()
        update.message = MagicMock()
        update.message.reply_text = AsyncMock()

        context = MagicMock()
        context.args = ["en"]

        await translate_text(update, context)

        update.message.reply_text.assert_called_once_with("Usage: /translate <language_code> <text_to_translate>")

    @patch('main.genai.GenerativeModel')
    async def test_analyze_sentiment_success(self, MockGenerativeModel):
        """Test the /sentiment command with valid input."""
        mock_gemini_response = MagicMock()
        mock_gemini_response.text = "Positive: The text expresses a happy emotion."

        mock_model_instance = MockGenerativeModel.return_value
        mock_model_instance.generate_content_async = AsyncMock(return_value=mock_gemini_response)

        update = MagicMock()
        update.message = MagicMock()
        update.message.reply_text = AsyncMock()

        context = MagicMock()
        context.args = ["I", "love", "this", "day"]

        await analyze_sentiment(update, context)

        expected_prompt = ("Analyze the sentiment of the following text and classify it as positive, "
                           "negative, or neutral. Provide a brief explanation for your classification. "
                           "Text: 'I love this day'")
        mock_model_instance.generate_content_async.assert_called_once_with(expected_prompt)
        update.message.reply_text.assert_called_with("Positive: The text expresses a happy emotion.")

    async def test_analyze_sentiment_no_text(self):
        """Test the /sentiment command with no text."""
        update = MagicMock()
        update.message = MagicMock()
        update.message.reply_text = AsyncMock()

        context = MagicMock()
        context.args = []

        await analyze_sentiment(update, context)

        update.message.reply_text.assert_called_once_with("Usage: /sentiment <text_to_analyze>")

    @patch('main.genai.GenerativeModel')
    async def test_handle_message_chatbot(self, MockGenerativeModel):
        """Test the general message handler for chatbot functionality."""
        mock_gemini_response = MagicMock()
        mock_gemini_response.text = "That's an interesting question."

        mock_model_instance = MockGenerativeModel.return_value
        mock_model_instance.generate_content_async = AsyncMock(return_value=mock_gemini_response)

        update = MagicMock()
        update.message = MagicMock()
        update.message.text = "What is the meaning of life?"
        update.message.reply_text = AsyncMock()

        await handle_message(update, None)

        mock_model_instance.generate_content_async.assert_called_once_with("What is the meaning of life?")
        update.message.reply_text.assert_called_once_with("That's an interesting question.")

if __name__ == '__main__':
    unittest.main()
