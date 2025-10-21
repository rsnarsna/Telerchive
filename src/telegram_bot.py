"""
Simple Telegram Bot Handler

Sends messages automatically
"""
import logging
import os
from telegram import Bot

logger = logging.getLogger(__name__)


class TelegramBot:
    """Simple Telegram Bot that sends messages"""
    
    def __init__(self, token: str, db_handler):
        """
        Initialize Telegram Bot
        
        Args:
            token: Telegram Bot API token
            db_handler: MongoDB handler instance
        """
        self.token = token
        self.db = db_handler
        self.bot = Bot(token=token)
        self._initialized = False
    
    async def initialize(self):
        """Initialize the bot (must be called in async context)"""
        if not self._initialized:
            await self.bot.initialize()
            self._initialized = True
    
    async def send(self, chat_id: int, text: str):
        """
        Send a text message to a chat
        
        Args:
            chat_id: Telegram chat ID
            text: Message text to send
            
        Returns:
            dict: Message metadata (message_id, chat_id, text)
        """
        try:
            # Send message
            sent = await self.bot.send_message(chat_id=chat_id, text=text)
            
            # Store in database
            message_data = {
                'chat_id': chat_id,
                'message_id': sent.message_id,
                'date': sent.date.isoformat(),
                'from_id': self.bot.id,
                'from_username': 'bot',
                'text': text,
                'media': []
            }
            self.db.add(message_data)
            
            # Return metadata
            result = {
                'message_id': sent.message_id,
                'chat_id': chat_id,
                'text': text
            }
            
            logger.info(f"✓ Message sent: '{text}' -> chat_id={chat_id}, message_id={sent.message_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error: {e}")
            raise
    
    async def send_file(self, chat_id: int, file_path: str, caption: str = None):
        """
        Send a file (document, image, video, etc.) to a chat
        
        Args:
            chat_id: Telegram chat ID
            file_path: Path to the file to send
            caption: Optional caption for the file
            
        Returns:
            dict: File metadata (message_id, chat_id, file_name, file_size, file_type, caption)
        """
        try:
            # Check if file exists
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path)
            
            # Determine file type and send accordingly
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
                # Send as photo
                with open(file_path, 'rb') as f:
                    sent = await self.bot.send_photo(chat_id=chat_id, photo=f, caption=caption)
                file_type = 'photo'
            elif file_ext in ['.mp4', '.mov', '.avi', '.mkv']:
                # Send as video
                with open(file_path, 'rb') as f:
                    sent = await self.bot.send_video(chat_id=chat_id, video=f, caption=caption)
                file_type = 'video'
            else:
                # Send as document
                with open(file_path, 'rb') as f:
                    sent = await self.bot.send_document(chat_id=chat_id, document=f, caption=caption)
                file_type = 'document'
            
            # Store in database
            file_data = {
                'chat_id': chat_id,
                'message_id': sent.message_id,
                'date': sent.date.isoformat(),
                'from_id': self.bot.id,
                'from_username': 'bot',
                'text': caption or '',
                'media': [{
                    'type': file_type,
                    'file_name': file_name,
                    'file_size': file_size
                }]
            }
            self.db.add(file_data)
            
            # Return metadata
            result = {
                'message_id': sent.message_id,
                'chat_id': chat_id,
                'file_name': file_name,
                'file_size': file_size,
                'file_type': file_type,
                'caption': caption or ''
            }
            
            logger.info(f"✓ File sent: '{file_name}' ({file_type}) -> chat_id={chat_id}, message_id={sent.message_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error sending file: {e}")
            raise
    
    def _extract_message_data(self, update):
        """
        Extract message data from an update (helper method)
        
        Args:
            update: Telegram update object
            
        Returns:
            dict: Message metadata or None if no message
        """
        if not update.message:
            return None
        
        msg = update.message
        
        # Extract basic message info
        update_data = {
            'update_id': update.update_id,
            'message_id': msg.message_id,
            'chat_id': msg.chat.id,
            'date': msg.date.isoformat(),
            'from_id': msg.from_user.id if msg.from_user else None,
            'from_username': msg.from_user.username if msg.from_user else None,
            'from_first_name': msg.from_user.first_name if msg.from_user else None,
            'text': msg.text or msg.caption or '',
            'media': []
        }
        
        # Check for document
        if msg.document:
            update_data['media'].append({
                'type': 'document',
                'file_id': msg.document.file_id,
                'file_name': msg.document.file_name,
                'file_size': msg.document.file_size,
                'mime_type': msg.document.mime_type
            })
        
        # Check for photo
        if msg.photo:
            largest_photo = msg.photo[-1]
            update_data['media'].append({
                'type': 'photo',
                'file_id': largest_photo.file_id,
                'file_size': largest_photo.file_size,
                'width': largest_photo.width,
                'height': largest_photo.height
            })
        
        # Check for video
        if msg.video:
            update_data['media'].append({
                'type': 'video',
                'file_id': msg.video.file_id,
                'file_name': msg.video.file_name,
                'file_size': msg.video.file_size,
                'duration': msg.video.duration,
                'mime_type': msg.video.mime_type
            })
        
        # Check for audio
        if msg.audio:
            update_data['media'].append({
                'type': 'audio',
                'file_id': msg.audio.file_id,
                'file_name': msg.audio.file_name,
                'file_size': msg.audio.file_size,
                'duration': msg.audio.duration,
                'mime_type': msg.audio.mime_type
            })
        
        # Check for voice
        if msg.voice:
            update_data['media'].append({
                'type': 'voice',
                'file_id': msg.voice.file_id,
                'file_size': msg.voice.file_size,
                'duration': msg.voice.duration,
                'mime_type': msg.voice.mime_type
            })
        
        return update_data
    
    async def receive_latest(self, offset: int = None, limit: int = 100, skip_existing: bool = True):
        """
        Receive latest messages from users (WITHOUT saving to database)
        
        Args:
            offset: Identifier of the first update to be returned
            limit: Number of updates to retrieve (max 100)
            skip_existing: If True, skip messages already in DB. If False, return all latest messages.
            
        Returns:
            list: List of message metadata (NOT saved to DB)
        """
        try:
            updates = await self.bot.get_updates(offset=offset, limit=limit, timeout=30)
            
            new_messages = []
            
            for update in updates:
                update_data = self._extract_message_data(update)
                if not update_data:
                    continue
                
                # Check if we should skip existing messages
                if skip_existing and self.db.exists(update_data['message_id']):
                    logger.info(f"⊘ Skipping existing message {update_data['message_id']}")
                    continue
                
                # Return without saving to database
                new_messages.append(update_data)
                logger.info(f"✓ Received message {update_data['message_id']} from {update_data['from_username']} (NOT saved to DB)")
            
            return new_messages
            
        except Exception as e:
            logger.error(f"Error receiving updates: {e}")
            raise
    
    async def get_updates(self, offset: int = None, limit: int = 100):
        """
        Get updates (messages) from users and SAVE to database
        
        Args:
            offset: Identifier of the first update to be returned
            limit: Number of updates to retrieve (max 100)
            
        Returns:
            list: List of updates with message metadata (saved to DB)
        """
        try:
            updates = await self.bot.get_updates(offset=offset, limit=limit, timeout=30)
            
            processed_updates = []
            
            for update in updates:
                update_data = self._extract_message_data(update)
                if not update_data:
                    continue
                
                # Check if message already exists in database
                if self.db.exists(update_data['message_id']):
                    logger.info(f"⊘ Skipping existing message {update_data['message_id']}")
                    continue
                
                # Store in database (only new messages)
                self.db.add(update_data)
                
                processed_updates.append(update_data)
                logger.info(f"✓ Saved message {update_data['message_id']} from {update_data['from_username']}")
            
            return processed_updates
            
        except Exception as e:
            logger.error(f"Error getting updates: {e}")
            raise
    
    async def download_file(self, file_id: str, destination_path: str):
        """
        Download a file from Telegram
        
        Args:
            file_id: Telegram file ID
            destination_path: Local path where to save the file
            
        Returns:
            dict: Download metadata (file_path, file_size)
        """
        try:
            # Get file info
            file = await self.bot.get_file(file_id)
            
            # Download file
            await file.download_to_drive(destination_path)
            
            file_size = os.path.getsize(destination_path)
            
            result = {
                'file_path': destination_path,
                'file_size': file_size,
                'file_id': file_id
            }
            
            logger.info(f"✓ Downloaded file {file_id} to {destination_path} ({file_size} bytes)")
            return result
            
        except Exception as e:
            logger.error(f"Error downloading file: {e}")
            raise

