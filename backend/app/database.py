from pymongo import MongoClient
from app.config import settings

client = MongoClient(settings.MONGODB_URL)
db = client.mydatabase

# Collections
users_collection = db["users"]
applications_collection = db["applications"]
predictions_collection = db["predictions"]
documents_collection = db["documents"]

# Create indexes
users_collection.create_index("email", unique=True)
applications_collection.create_index("user_id")
predictions_collection.create_index("application_id")