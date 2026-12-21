"""
CRUD_Python_Module.py

This module provides a reusable CRUD class for interacting with a MongoDB
database. It currently implements Create and Read functionality (the "C" and
"R" of CRUD) and is designed to be extended with Update and Delete methods
for Project One.

Usage:
    from CRUD_Python_Module import CRUD
    crud = CRUD("mongodb://aacuser:password@localhost:27017/aac")
    crud.create({"animal_id": "A12345", "name": "Buddy"})
    results = crud.read({"name": "Buddy"})
"""

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, PyMongoError


class CRUD:
    """A class that encapsulates Create and Read operations for MongoDB."""

    def __init__(self, username, password, host="localhost", port=27017,
                 database="aac", collection="animals"):
        """
        Initialize the CRUD class and connect to MongoDB.

        :param username: MongoDB username (e.g., "aacuser")
        :param password: MongoDB password
        :param host: MongoDB host (default "localhost")
        :param port: MongoDB port (default 27017)
        :param database: Database name (default "aac")
        :param collection: Collection name (default "animals")
        """
        self.host = host
        self.port = port
        self.database_name = database
        self.collection_name = collection

        try:
            # Build authenticated connection URI
            uri = f"mongodb://{username}:{password}@{host}:{port}/?authSource=admin"
            self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)

            # Force a connection check so auth failures surface immediately
            self.client.admin.command("ping")

            self.database = self.client[self.database_name]
            self.collection = self.database[self.collection_name]

        except ConnectionFailure as e:
            raise ConnectionFailure(
                f"Could not connect to MongoDB at {host}:{port} - {e}"
            )
        except PyMongoError as e:
            raise PyMongoError(f"MongoDB error during initialization: {e}")

    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------
    def create(self, data):
        """
        Insert a single document into the collection.

        :param data: A dictionary of key/value pairs representing the document.
        :return: True if the insert succeeded, False otherwise.
        """
        if not isinstance(data, dict) or not data:
            print("Error: 'data' must be a non-empty dictionary.")
            return False

        try:
            result = self.collection.insert_one(data)
            return result.acknowledged and result.inserted_id is not None
        except PyMongoError as e:
            print(f"Create failed: {e}")
            return False

    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------
    def read(self, query):
        """
        Query the collection for documents matching the given criteria.

        :param query: A dictionary of key/value lookup pairs (may be empty
                      to return all documents).
        :return: A list of matching documents if successful, otherwise [].
        """
        if query is None:
            query = {}

        if not isinstance(query, dict):
            print("Error: 'query' must be a dictionary.")
            return []

        try:
            cursor = self.collection.find(query)
            return list(cursor)  # exhaust cursor into a list
        except PyMongoError as e:
            print(f"Read failed: {e}")
            return []
    # ------------------------------------------------------------------
    # UPDATE
    # ------------------------------------------------------------------
    def update(self, query, update_data):
        """
        Query for and change document(s) from the collection.

        :param query: A dictionary of key/value lookup pairs to find the document(s).
        :param update_data: A dictionary of key/value pairs to update.
        :return: The number of objects modified in the collection.
        """
        if not isinstance(query, dict) or not isinstance(update_data, dict):
            print("Error: 'query' and 'update_data' must be dictionaries.")
            return 0

        try:
            # Use update_many to allow modifying multiple documents
            result = self.collection.update_many(query, {'$set': update_data})
            return result.modified_count
        except PyMongoError as e:
            print(f"Update failed: {e}")
            return 0

    # ------------------------------------------------------------------
    # DELETE
    # ------------------------------------------------------------------
    def delete(self, query):
        """
        Query for and remove document(s) from the collection.

        :param query: A dictionary of key/value lookup pairs to find the document(s) to remove.
        :return: The number of objects removed from the collection.
        """
        if not isinstance(query, dict):
            print("Error: 'query' must be a dictionary.")
            return 0

        try:
            # Use delete_many to allow deleting multiple documents
            result = self.collection.delete_many(query)
            return result.deleted_count
        except PyMongoError as e:
            print(f"Delete failed: {e}")
            return 0

    # ------------------------------------------------------------------
    # Cleanup
    # ------------------------------------------------------------------
    def close(self):
        """Close the MongoDB client connection."""
        if self.client:
            self.client.close()