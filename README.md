# AI Assistant

<p align="center">
  <strong>Developed by Hy The DEV</strong>
  <br/>
  Smart Conversations. Natural Responses.
</p>

An AI-powered Discord conversation assistant built with **Python, Tkinter, and Google Gemini Vision**.

AI Assistant helps users understand Discord conversations, analyze context, and generate natural, relevant replies in English with Vietnamese translations.

## About the Developer

**Hy The DEV** – Developer of AI Assistant.

This project was created to make Discord community interactions smarter, more natural, and more efficient through AI-powered conversation analysis.

## Features

- **Discord Screenshot Capture** – Select a specific area of your screen to capture Discord conversations.
- **AI-Powered Context Analysis** – Uses Google Gemini Vision to understand messages and conversation context.
- **Natural Reply Suggestions** – Generates relevant replies in different styles:
  - Natural – Casual and friendly responses.
  - Funny – Playful and humorous responses.
  - Helpful – Useful and relevant responses.
- **English & Vietnamese** – Every suggestion includes a Vietnamese translation.
- **Global Hotkey** – Press `Ctrl + Shift + Space` to start capturing.
- **Copy to Clipboard** – Easily copy AI-generated suggestions.
- **Simple Desktop Interface** – Built with Python Tkinter.

> **Privacy & Control:** The application analyzes screenshots selected by the user. It does not automatically send messages to Discord. Every response is reviewed and sent manually by the user.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Tkinter | Desktop user interface |
| Google Gemini API | AI-powered image and conversation analysis |
| Google Gen AI SDK | Gemini API integration |
| MSS | Screen capture |
| Pillow | Image processing |
| Keyboard | Global hotkey support |
| Python-dotenv | Environment variable management |

## Requirements

- Windows 10 or Windows 11
- Python 3.10 or later
- Google Gemini API key
- Internet connection

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/23gihy/Customer-Support.git
cd Customer-Support
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Gemini API Configuration

### 1. Get a Gemini API key

Visit [Google AI Studio](https://aistudio.google.com/apikey) and create your API key.

### 2. Create a `.env` file

Create a `.env` file in the project root directory:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_supported_gemini_model
```

Replace the placeholders with your actual API key and a Gemini model available to your account.

**Important:** Never share your API key or upload your `.env` file to GitHub.

## Usage

### 1. Launch the application

```powershell
python app.py
```

Or use the included startup script:

```text
Start_LevelUp_AI.bat
```

### 2. Capture a Discord conversation

1. Open Discord and navigate to the conversation.
2. Launch AI Assistant.
3. Click **Capture Discord Chat** or press `Ctrl + Shift + Space`.
4. Drag your mouse to select the conversation area.
5. Press `ESC` to cancel the capture.

### 3. Review AI suggestions

Wait for Gemini to analyze the screenshot.

The application will display suggested replies in English and Vietnamese.

### 4. Copy and respond

- Choose a reply that fits the conversation.
- Click **Copy All Results** to copy the suggestions.
- Paste your preferred response into Discord manually.

AI Assistant does not send messages automatically.

## Project Structure

```text
Customer-Support/
│
├── app.py
├── requirements.txt
├── Start_LevelUp_AI.bat
├── test_vision.py
├── test_discord.png
├── knowledge_base.md
├── .gitignore
├── .env
└── README.md
```

## Troubleshooting

| Issue | Suggested solution |
|---|---|
| `ModuleNotFoundError` | Activate `.venv` and install dependencies again. |
| Missing `GEMINI_API_KEY` | Check your `.env` file and API key. |
| Missing `GEMINI_MODEL` | Set a supported model name in `.env`. |
| Gemini API errors | Check your internet connection, API quota, and model availability. |
| Hotkey unavailable | Use the Capture Discord Chat button instead. |

## Security Notes

- Keep your Gemini API key private.
- Never commit `.env` or virtual environment folders.
- Review AI-generated replies before posting.
- Avoid capturing sensitive information or private conversations without permission.

## License

No license has been specified for this repository yet.

---

<p align="center">
  <strong>AI Assistant</strong>
  <br/>
  Created with passion by <strong>Hy The DEV</strong>
  <br/>
  Smart Conversations. Natural Responses.
</p>