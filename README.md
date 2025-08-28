# AI-Powered Telegram Bot with Google Gemini

This is a multi-functional Telegram bot that uses the Google Gemini API to provide several AI-powered features, including natural conversation, translation, and sentiment analysis.

## Features

- **Natural Conversation**: Chat with the bot as you would with a person. It uses Google's `gemini-pro` model to understand and respond to your messages.
- **Image Generation (Descriptive)**: Use the `/generate_image` command to get a descriptive text of what an AI-generated image might look like. (Note: The current Gemini API version via this library does not support direct image generation).
- **Translation**: Translate text into various languages using the `/translate` command.
- **Sentiment Analysis**: Analyze the sentiment of a piece of text with the `/sentiment` command to determine if it's positive, negative, or neutral.

## Setup Instructions

Follow these steps to get your own instance of the bot running.

### Prerequisites

- Python 3.7+
- A Telegram account
- A Google API Key with the Gemini API enabled

### 1. Clone the Repository

```bash
git clone <repository_url>
cd <repository_directory>
```

### 2. Create a Virtual Environment (Recommended)

It's good practice to create a virtual environment to manage the project's dependencies.

```bash
python -m venv venv
source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
```

### 3. Install Dependencies

Install the necessary Python libraries using pip.

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

The bot requires two secret keys to function: your Telegram Bot Token and your Google API Key.

1.  **Create a `.env` file**: In the root of the project, create a new file named `.env`. You can do this by copying the example file:
    ```bash
    cp .env.example .env
    ```
2.  **Get your Telegram Bot Token**:
    - Open Telegram and search for the **BotFather**.
    - Start a chat and use the `/newbot` command.
    - Follow the instructions to create a new bot. BotFather will give you a token.
    - Copy this token.
3.  **Get your Google API Key**:
    - Go to the [Google AI Studio](https://aistudio.google.com/).
    - Click on "**Get API key**" and create a new API key in a new or existing project.
    - Copy this key.
4.  **Edit the `.env` file**: Open the `.env` file and paste your keys into the respective fields:
    ```
    TELEGRAM_BOT_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
    GOOGLE_API_KEY="YOUR_GOOGLE_API_KEY"
    ```

### 5. Run the Bot

Once the setup is complete, you can start the bot with the following command:

```bash
python main.py
```

The bot will start polling for new messages. You can now find your bot on Telegram and start interacting with it.

## How to Use

- **Chat**: Simply send any message to the bot.
- **/start**: Displays the welcome message and a list of commands.
- **/generate_image `<prompt>`**: The bot will provide a text description for the given image prompt.
  - Example: `/generate_image a photo of a cat sitting on a pile of books`
- **/translate `<lang_code> <text>`**: Translates the text to the specified language.
  - Example: `/translate es Hello, how are you?`
- **/sentiment `<text>`**: Analyzes the sentiment of the provided text.
  - Example: `/sentiment I love this beautiful day!`
