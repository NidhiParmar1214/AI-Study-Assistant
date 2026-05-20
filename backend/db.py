from pymongo import MongoClient

MONGO_URL = "mongodb+srv://nidhiparmar1214_db_user:D8I5BIkAblm5UbIW@cluster0.gk6qsdw.mongodb.net/?appName=Cluster0"

client = MongoClient(MONGO_URL)

db = client["ai_study_assistant"]

users_collection = db["users"]

print("MongoDB Connected")