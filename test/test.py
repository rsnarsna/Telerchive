"""Simple Bot Test"""
import os, sys, asyncio, logging
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from dotenv import load_dotenv
from src.mongodb_handler import MongoDBHandler
from src.telegram_bot import TelegramBot

logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
load_dotenv()

async def main():
    token, chat_id = os.getenv('TELEGRAM_TOKEN'), int(os.getenv('CHAT_ID', 0))
    if not token or not chat_id:
        print("ERROR: Missing credentials")
        sys.exit(1)
    
    db = MongoDBHandler(os.getenv('MONGO_URI', 'mongodb://localhost:27017'), os.getenv('MONGO_DB', 'telegram_store'))
    if not db.connect():
        print("ERROR: DB connection failed")
        sys.exit(1)
    
    try:
        bot = TelegramBot(token, db)
        await bot.initialize()
        print(f"\nBot: @{(await bot.bot.get_me()).username}, Chat: {chat_id}\n{'='*60}")
        
        # Test 1: Send message
        print("\n[1] Send Message")
        r = await bot.send(chat_id, "Test")
        print(f"    ID: {r['message_id']}")
        
        # Test 2: Receive without saving
        print("\n[2] Receive (No Save)")
        msgs = await bot.receive_latest()
        print(f"    Received: {len(msgs)} (NOT saved)")
        
        # Test 3: Receive and save
        print("\n[3] Receive and Save")
        before = db.messages.count_documents({})
        msgs = await bot.get_updates()
        after = db.messages.count_documents({})
        print(f"    Received: {len(msgs)}, DB: {before}->{after}\n")
        
        print("="*60 + "\nDone\n")
    except Exception as e:
        print(f"ERROR: {e}")
    finally:
        db.close()

if __name__ == '__main__':
    asyncio.run(main())
