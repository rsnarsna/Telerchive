"""MongoDB Handler for Telerchive

This module provides a clean interface for MongoDB CRUD operations
specifically designed for storing Telegram message metadata for Telerchive.
"""
import logging
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import ConnectionFailure, DuplicateKeyError

logger = logging.getLogger(__name__)


class MongoDBHandler:
    """MongoDB Handler for Telegram message storage and retrieval"""
    
    def __init__(self, mongo_uri: str, database_name: str):
        """
        Initialize MongoDB connection
        
        Args:
            mongo_uri: MongoDB connection string
            database_name: Name of the database to use
        """
        self.mongo_uri = mongo_uri
        self.database_name = database_name
        self.client: Optional[MongoClient] = None
        self.db: Optional[Database] = None
        self.messages: Optional[Collection] = None
    
    def connect(self) -> bool:
        """
        Establish connection to MongoDB and validate it
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            logger.info(f'Connecting to MongoDB at {self.mongo_uri}...')
            self.client = MongoClient(self.mongo_uri, serverSelectionTimeoutMS=5000)
            
            # Test connection
            self.client.admin.command('ping')
            logger.info('✓ MongoDB connection successful')
            
            # Get database and collection
            self.db = self.client[self.database_name]
            self.messages = self.db['messages']
            logger.info(f'✓ Database: {self.database_name}')
            
            # Create indexes
            self._create_indexes()
            
            return True
            
        except ConnectionFailure as e:
            logger.error(f'Failed to connect to MongoDB: {e}')
            return False
        except Exception as e:
            logger.error(f'Unexpected error during connection: {e}')
            return False
    
    def _create_indexes(self):
        """Create database indexes for better query performance"""
        try:
            self.messages.create_index('chat_id')
            self.messages.create_index('message_id', unique=True)
            self.messages.create_index('date')
            self.messages.create_index([('chat_id', 1), ('date', -1)])
            logger.info('✓ Database indexes ready')
        except Exception as e:
            logger.warning(f'Index creation warning: {e}')
    
    def close(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            logger.info('MongoDB connection closed')
    
    # CREATE Operations
    
    def add(self, message_data: Dict[str, Any]) -> Optional[str]:
        """
        Add a single message to the database
        
        Args:
            message_data: Dictionary containing message metadata
            
        Returns:
            str: Inserted document ID, or None if failed
        """
        try:
            result = self.messages.insert_one(message_data)
            logger.info(f'Stored message {message_data.get("message_id")} -> _id={result.inserted_id}')
            return str(result.inserted_id)
        except DuplicateKeyError:
            logger.warning(f'Message {message_data.get("message_id")} already exists')
            return None
        except Exception as e:
            logger.error(f'Failed to insert message: {e}')
            return None
    
    # READ Operations
    
    def exists(self, message_id: int) -> bool:
        """
        Check if a message already exists in the database
        
        Args:
            message_id: Telegram message ID
            
        Returns:
            bool: True if message exists, False otherwise
        """
        try:
            count = self.messages.count_documents({'message_id': message_id}, limit=1)
            return count > 0
        except Exception as e:
            logger.error(f'Failed to check if message {message_id} exists: {e}')
            return False
    
    def get(self, message_id: int) -> Optional[Dict[str, Any]]:
        """
        Get a message by its message_id
        
        Args:
            message_id: Telegram message ID
            
        Returns:
            Dict: Message document or None if not found
        """
        try:
            doc = self.messages.find_one({'message_id': message_id})
            if doc:
                doc['_id'] = str(doc['_id'])
            return doc
        except Exception as e:
            logger.error(f'Failed to retrieve message {message_id}: {e}')
            return None
    
    # UPDATE Operations
    
    def edit(self, message_id: int, updates: Dict[str, Any]) -> bool:
        """
        Edit a message by its message_id
        
        Args:
            message_id: Telegram message ID
            updates: Dictionary of fields to update
            
        Returns:
            bool: True if update successful, False otherwise
        """
        try:
            result = self.messages.update_one(
                {'message_id': message_id},
                {'$set': updates}
            )
            if result.modified_count > 0:
                logger.info(f'Updated message {message_id}')
                return True
            return False
        except Exception as e:
            logger.error(f'Failed to update message {message_id}: {e}')
            return False
    
    # DELETE Operations
    
    def remove(self, message_id: int) -> bool:
        """
        Remove a message by its message_id
        
        Args:
            message_id: Telegram message ID
            
        Returns:
            bool: True if deletion successful, False otherwise
        """
        try:
            result = self.messages.delete_one({'message_id': message_id})
            if result.deleted_count > 0:
                logger.info(f'Deleted message {message_id}')
                return True
            return False
        except Exception as e:
            logger.error(f'Failed to delete message {message_id}: {e}')
            return False
