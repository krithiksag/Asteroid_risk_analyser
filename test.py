from pymongo import MongoClient
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
MONGO_USER = os.getenv("MONGO_USER")
MONGO_PASS = os.getenv("MONGO_PASS")
MONGO_CLUSTER = os.getenv("MONGO_CLUSTER")
MONGO_DB = os.getenv("MONGO_DB")

# Construct MongoDB URI
mongo_uri = f"mongodb+srv://{MONGO_USER}:{MONGO_PASS}@{MONGO_CLUSTER}.mongodb.net/{MONGO_DB}?retryWrites=true&w=majority"

try:
    # Connect to MongoDB
    client = MongoClient(mongo_uri)
    db = client[MONGO_DB]
    
    # List collections to test connection
    collections = db.list_collection_names()
    print(f"✅ Connected successfully to database '{MONGO_DB}'. Collections: {collections}")
except Exception as e:
    print(f"❌ Connection failed: {e}")
