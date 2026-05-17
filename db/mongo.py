# db/mongo.py
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(os.getenv("MONGO_URI"))
ideas_db = client['IdeaDrop']
movies_db = client['sample_mflix']
restaurants_db = client['sample_restaurants']

