"""
Telerchive CLI Tool

Simple command-line interface for Telerchive (Telegram archival tool)

⚠️ EDUCATIONAL PURPOSE ONLY ⚠️
This software is for learning and educational purposes only.
DO NOT use for spam, harassment, or illegal activities.
Users are responsible for complying with Telegram ToS and all applicable laws.
"""
import os
import sys
import asyncio
import argparse
from dotenv import load_dotenv
from src.mongodb_handler import MongoDBHandler
from src.telegram_bot import TelegramBot

load_dotenv()

# CLI branding
PROJECT_NAME = 'Telerchive'
VERSION = '0.1.0'
TAGLINE = 'Telegram archival tool — store and retrieve messages & files'


def print_banner():
    """Print a compact professional banner for the CLI"""
    banner = f"{PROJECT_NAME} v{VERSION} — {TAGLINE}"
    sep = '─' * len(banner)
    print()
    print(sep)
    print(banner)
    print(sep)
    print()


async def send_message(bot, chat_id, text):
    """Send a text message"""
    result = await bot.send(chat_id, text)
    print(f"✅ Message sent - ID: {result['message_id']}")
    return result


async def send_file(bot, chat_id, file_path, caption=None):
    """Send any type of file (photo, video, document, etc.)"""
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return None
    
    file_name = os.path.basename(file_path)
    file_size = os.path.getsize(file_path)
    
    print(f"📤 Sending: {file_name} ({file_size:,} bytes)")
    
    result = await bot.send_file(chat_id, file_path, caption)
    
    print(f"✅ File sent successfully!")
    print(f"   Message ID: {result['message_id']}")
    print(f"   Type: {result['file_type']}")
    print(f"   File: {result['file_name']}")
    print(f"   Size: {result['file_size']:,} bytes")
    
    return result


async def receive_messages(bot, save=False, show_details=False):
    """Receive messages with full details"""
    if save:
        messages = await bot.get_updates()
        print(f"📥 Received {len(messages)} message(s) - SAVED to DB")
    else:
        messages = await bot.receive_latest()
        print(f"📥 Received {len(messages)} message(s) - NOT saved")
    
    if not messages:
        print("   No new messages")
        return messages
    
    print()
    for i, msg in enumerate(messages, 1):
        print(f"[{i}] Message ID: {msg['message_id']}")
        print(f"    From: {msg['from_first_name']} (@{msg['from_username']})")
        print(f"    Chat ID: {msg['chat_id']}")
        print(f"    Date: {msg['date']}")
        
        if msg['text']:
            text = msg['text'][:100] + "..." if len(msg['text']) > 100 else msg['text']
            print(f"    Text: {text}")
        
        # Show media details
        if msg['media']:
            print(f"    📎 Media: {len(msg['media'])} file(s)")
            
            if show_details:
                for j, media in enumerate(msg['media'], 1):
                    print(f"       [{j}] Type: {media['type']}")
                    if 'file_name' in media:
                        print(f"           Name: {media['file_name']}")
                    if 'file_size' in media:
                        print(f"           Size: {media['file_size']:,} bytes")
                    if 'file_id' in media:
                        print(f"           ID: {media['file_id'][:30]}...")
        print()
    
    return messages


async def download_file(bot, file_id, output_path):
    """Download a file from Telegram"""
    try:
        print(f"⬇️  Downloading file: {file_id[:20]}...")
        result = await bot.download_file(file_id, output_path)
        print(f"✅ Downloaded to: {result['file_path']}")
        print(f"   Size: {result['file_size']:,} bytes")
        return result
    except Exception as e:
        print(f"❌ Download failed: {e}")
        return None


async def main():
    # Display CLI banner
    print_banner()
    parser = argparse.ArgumentParser(
        description='Telegram Bot CLI - Send/Receive messages and files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  Send message:     python cli.py send -t "Hello"
  Send file:        python cli.py file -f photo.jpg -c "My photo"
  Send document:    python cli.py file -f report.pdf
  Receive messages: python cli.py receive
  Receive & save:   python cli.py receive --save --details
  Download file:    python cli.py download -i FILE_ID -o output.jpg
        '''
    )
    
    parser.add_argument('command', 
                       choices=['send', 'file', 'receive', 'download'], 
                       help='Command to execute')
    parser.add_argument('--text', '-t', help='Message text to send')
    parser.add_argument('--file', '-f', help='File path to send (any type: photo, video, doc, etc.)')
    parser.add_argument('--caption', '-c', help='File caption')
    parser.add_argument('--chat', help='Chat ID (default: from .env)')
    parser.add_argument('--save', action='store_true', 
                       help='Save received messages to DB')
    parser.add_argument('--details', '-d', action='store_true',
                       help='Show detailed message info (for receive)')
    parser.add_argument('--file-id', '-i', help='File ID to download')
    parser.add_argument('--output', '-o', help='Output file path for download')
    
    args = parser.parse_args()
    
    # Get credentials
    token = os.getenv('TELEGRAM_TOKEN')
    chat_id = args.chat or os.getenv('CHAT_ID')
    
    if not token:
        print("❌ TELEGRAM_TOKEN not found in .env")
        sys.exit(1)
    
    if not chat_id and args.command not in ['receive', 'download']:
        print("❌ CHAT_ID not found in .env or --chat")
        sys.exit(1)
    
    if chat_id:
        chat_id = int(chat_id)
    
    # Connect to DB
    db = MongoDBHandler(
        os.getenv('MONGO_URI', 'mongodb://localhost:27017'),
        os.getenv('MONGO_DB', 'telegram_store')
    )
    
    if not db.connect():
        print("❌ Failed to connect to MongoDB")
        sys.exit(1)
    
    try:
        # Initialize bot
        bot = TelegramBot(token, db)
        await bot.initialize()
        
        print()
        
        # Execute command
        if args.command == 'send':
            if not args.text:
                print("❌ Use --text to specify message")
                sys.exit(1)
            await send_message(bot, chat_id, args.text)
        
        elif args.command == 'file':
            if not args.file:
                print("❌ Use --file to specify file path")
                sys.exit(1)
            await send_file(bot, chat_id, args.file, args.caption)
        
        elif args.command == 'receive':
            await receive_messages(bot, save=args.save, show_details=args.details)
        
        elif args.command == 'download':
            if not args.file_id:
                print("❌ Use --file-id to specify file ID")
                sys.exit(1)
            if not args.output:
                print("❌ Use --output to specify output path")
                sys.exit(1)
            await download_file(bot, args.file_id, args.output)
    
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    
    finally:
        db.close()


if __name__ == '__main__':
    asyncio.run(main())
