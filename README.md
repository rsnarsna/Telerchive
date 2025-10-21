# Telerchive

Simple Telegram bot and archival tool with MongoDB storage and CLI interface. (Telerchive)

## ⚠️ IMPORTANT DISCLAIMER

**🎓 EDUCATIONAL PURPOSE ONLY**

This project is created **solely for educational and learning purposes** to demonstrate:
- Telegram Bot API integration
- MongoDB database operations
- Python async programming
- CLI tool development

**❌ PROHIBITED USES:**
- Spam or mass messaging
- Unauthorized data collection
- Harassment or malicious activities
- Violation of Telegram Terms of Service
- Any illegal activities

**⚖️ LICENSE & LIABILITY:**

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND. The authors and contributors are **NOT RESPONSIBLE** for any misuse, illegal activities, or damages caused by using this software.

**By using this software, you agree to:**
1. Use it only for legitimate, legal, and educational purposes
2. Comply with Telegram's Terms of Service
3. Respect user privacy and data protection laws
4. Take full responsibility for your actions

**🚨 VIOLATIONS MAY RESULT IN:**
- Telegram account suspension/ban
- Legal consequences
- Criminal charges (depending on jurisdiction)

**Use responsibly and ethically!**

---

## Features

- ✅ Send messages and files (all types)
- ✅ Receive messages with full details
- ✅ Download files from Telegram
- ✅ MongoDB storage with auto-deduplication
- ✅ Simple CLI tool
- ✅ Programmatic API

## Quick Start

### CLI Usage

```bash
# Send a message
python cli.py send --text "Hello"

# Send any file type (photo, video, document, etc.)
python cli.py file --file photo.jpg --caption "My photo"
python cli.py file --file report.pdf
python cli.py file --file video.mp4

# Receive messages (no save)
python cli.py receive

# Receive with details
python cli.py receive --details

# Receive and save to DB
python cli.py receive --save --details

# Download a file
python cli.py download --file-id "FILE_ID" --output photo.jpg
```

## CLI Commands Reference

### Send Message
```bash
python cli.py send --text "Your message"
python cli.py send -t "Hello" --chat 123456789
```

### Send File (All Types Supported)

**Documents** (PDF, TXT, DOCX, CSV, etc.)
```bash
python cli.py file -f document.pdf -c "Report"
python cli.py file -f data.csv
```

**Photos** (JPG, PNG, GIF, etc.)
```bash
python cli.py file -f photo.jpg -c "Screenshot"
```

**Videos** (MP4, AVI, MOV, etc.)
```bash
python cli.py file -f video.mp4
```

**Other Files** (ZIP, Audio, etc.)
```bash
python cli.py file -f archive.zip -c "Backup"
python cli.py file -f song.mp3
```

### Receive Messages

```bash
# Basic receive (no save)
python cli.py receive

# With detailed info (shows file details)
python cli.py receive --details
python cli.py receive -d

# Save to database
python cli.py receive --save

# Save with full details
python cli.py receive --save --details
```

### Download Files

```bash
python cli.py download -i "AgACAgUAAx..." -o output.jpg
python cli.py download --file-id "FILE_ID" --output document.pdf
```

## CLI Options

| Option | Short | Description |
|--------|-------|-------------|
| `--text` | `-t` | Message text to send |
| `--file` | `-f` | File path (all types supported) |
| `--caption` | `-c` | File caption |
| `--chat` | | Chat ID (overrides .env) |
| `--save` | | Save received messages to DB |
| `--details` | `-d` | Show detailed message/file info |
| `--file-id` | `-i` | File ID to download |
| `--output` | `-o` | Output file path |
| `--help` | `-h` | Show help |

## Programmatic API

### Programmatic Usage

```python
from src.telegram_bot import TelegramBot
from src.mongodb_handler import MongoDBHandler

# Initialize
db = MongoDBHandler(mongo_uri, db_name)
db.connect()
bot = TelegramBot(token, db)
await bot.initialize()

# Send message
result = await bot.send(chat_id, "Hello")
# Returns: {'message_id': 123, 'chat_id': 456, 'text': 'Hello'}

# Send file (any type)
result = await bot.send_file(chat_id, "file.pdf", "Caption")
# Returns: {'message_id': 124, 'chat_id': 456, 'file_name': 'file.pdf', 
#           'file_size': 1024, 'file_type': 'document', 'caption': 'Caption'}

# Receive messages (NOT saved to DB)
messages = await bot.receive_latest()
messages = await bot.receive_latest(skip_existing=False)  # Get all

# Receive and save to DB
messages = await bot.get_updates()

# Download file
result = await bot.download_file(file_id, "output.jpg")
# Returns: {'file_path': 'output.jpg', 'file_size': 1024, 'file_id': '...'}
```

## Bot Methods

### Bot Methods Reference

- **`send(chat_id, text)`** - Send text message, saves to DB
- **`send_file(chat_id, file_path, caption=None)`** - Send any file type, saves to DB
- **`receive_latest(offset=None, limit=100, skip_existing=True)`** - Get new messages, **NOT saved to DB**
- **`get_updates(offset=None, limit=100)`** - Get new messages, **SAVED to DB**
- **`download_file(file_id, destination_path)`** - Download file from Telegram

### Database Methods

- **`db.add(message_data)`** - Add message to database
- **`db.exists(message_id)`** - Check if message exists
- **`db.get(message_id)`** - Get message by ID
- **`db.edit(message_id, updates)`** - Update message
- **`db.remove(message_id)`** - Delete message

## Environment Variables

Create `.env` file:
```env
TELEGRAM_TOKEN=your_bot_token_here
CHAT_ID=your_chat_id_here
MONGO_URI=mongodb://localhost:27017
MONGO_DB=telegram_store
```

## Supported File Types

The bot automatically detects and handles:

- **Photos**: `.jpg`, `.jpeg`, `.png`, `.gif`, `.webp`
- **Videos**: `.mp4`, `.mov`, `.avi`, `.mkv`
- **Documents**: `.pdf`, `.doc`, `.docx`, `.txt`, `.csv`, `.xlsx`, `.zip`, etc.
- **Audio**: `.mp3`, `.wav`, `.ogg`, etc.
- **All other types** are sent as documents

## Message Structure

Received messages contain:
```python
{
    'message_id': 123,
    'chat_id': 987654321,
    'from_id': 123456,
    'from_username': 'user_name',
    'from_first_name': 'John',
    'date': '2025-10-21T20:30:53',
    'text': 'Message text',
    'media': [
        {
            'type': 'photo',  # or 'video', 'document', 'audio', 'voice'
            'file_id': 'AgACAgUAAx...',
            'file_name': 'photo.jpg',  # if available
            'file_size': 167770,
            'mime_type': 'image/jpeg'  # if available
        }
    ]
}
```

## File Structure

```
Telerchive/
├── LICENSE                  # MIT License with disclaimer
├── README.md                # Complete documentation
├── cli.py                   # CLI tool
├── main.py                  # Main entry point
├── src/
│   ├── mongodb_handler.py   # Database operations
│   └── telegram_bot.py      # Bot logic
└── test/
    └── test.py              # Test suite
```

## Testing

```bash
python test/test.py
```

---

## ⚖️ License

**MIT License** - See [LICENSE](LICENSE) file for details.

### Educational Use Only

This project is intended for **educational purposes only**. 

**The authors are NOT responsible for:**
- Misuse of this software
- Illegal activities
- Spam or harassment
- Violations of Telegram Terms of Service
- Any damages or legal consequences

**User Responsibilities:**
- ✅ Use only for learning and legitimate purposes
- ✅ Comply with all applicable laws
- ✅ Respect Telegram's Terms of Service
- ✅ Protect user privacy and data
- ✅ Use ethically and responsibly

**By using this software, you accept full responsibility for your actions.**

---

## 🔗 Resources

- [Telegram Bot API](https://core.telegram.org/bots/api)
- [Telegram Terms of Service](https://telegram.org/tos)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [Python Telegram Bot](https://python-telegram-bot.org/)

---

**© 2025 - Telerchive - Educational Project - Use Responsibly**
