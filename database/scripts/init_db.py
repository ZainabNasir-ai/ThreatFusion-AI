
from backend.services.db import db, client

# Define initial collections
collections = [
    "threats",
    "sources",
    "alerts",
    "analysis"
]

# Create collections if they do not already exist
existing = db.list_collection_names()

for collection in collections:
    if collection not in existing:
        db.create_collection(collection)
        print(f"Created collection: {collection}")
    else:
        print(f"Already exists: {collection}")

print("\nThreatFusion AI database initialized!")

client.close()
