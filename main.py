"""Telerchive - Main Entry Point

Simple archival bot that sends and retrieves Telegram messages and files.

⚠️ EDUCATIONAL PURPOSE ONLY ⚠️
This software is for learning and educational purposes only.
DO NOT use for spam, harassment, or illegal activities.
Users are responsible for complying with Telegram ToS and all applicable laws.
The authors are NOT responsible for any misuse or illegal activities.
"""
import os
import sys
import asyncio
import logging
from dotenv import load_dotenv
from src.mongodb_handler import MongoDBHandler
from src.telegram_bot import TelegramBot

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
MONGO_DB = os.getenv('MONGO_DB', 'telegram_store')


async def main():
    """Initialize Telegram bot - ready to send/receive messages"""
    # Check token
    if not TELEGRAM_TOKEN:
        logger.error("❌ TELEGRAM_TOKEN not found in .env file")
        sys.exit(1)
    
    # Initialize MongoDB
    logger.info("Connecting to MongoDB...")
    db = MongoDBHandler(MONGO_URI, MONGO_DB)
    
    if not db.connect():
        logger.error("❌ Failed to connect to MongoDB")
        sys.exit(1)
    
    try:
        # Initialize bot
        bot = TelegramBot(TELEGRAM_TOKEN, db)
        await bot.initialize()
        
        # Configure chat_id
        chat_id = int(os.getenv('CHAT_ID', '0'))
        
        # Validate chat_id
        if chat_id == 0:
            logger.error("❌ CHAT_ID not found in .env file or is invalid")
            sys.exit(1)
        
        print("\n" + "="*60)
        print("✅ BOT INITIALIZED SUCCESSFULLY!")
        print("="*60)
        print(f"Chat ID: {chat_id}")
        print(f"Bot ready to send/receive messages")
        print("="*60)
        
        # Example usage:
        
        # 1. Send a message:
        # result = await bot.send(chat_id, "Your message here")
        
        # 2. Send a file:
        # result = await bot.send_file(chat_id, "path/to/file.pdf", "Optional caption")
        
        # 3. Receive latest messages (WITHOUT saving to DB):
        # messages = await bot.receive_latest()
        # for msg in messages:
        #     print(f"From: {msg['from_username']}, Text: {msg['text']}")
        
        # 4. Receive and SAVE to DB:
        # messages = await bot.get_updates()
        
        print("\n💡 TIP: Use bot.receive_latest() to get new messages WITHOUT saving to DB")
        print("💡 TIP: Use bot.get_updates() to get new messages AND save to DB")
        print("\nBot is ready. Add your code here to send/receive messages.")
        
        return None
        
    except KeyboardInterrupt:
        logger.info("\n👋 Stopped by user")
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()
        logger.info("✓ MongoDB connection closed")


if __name__ == '__main__':
    asyncio.run(main())
