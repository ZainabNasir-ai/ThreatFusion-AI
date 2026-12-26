

from backend.services.db import db, client

# Retrieve the most recently inserted threat
threat = db.threats.find_one(
    {"threat_name": "Suspicious Phishing Email"}
)

if threat:
    print("Threat record retrieved successfully!")
    print("\nThreat Details:")

    for key, value in threat.items():
        print(f"{key}: {value}")
else:
    print("Threat record not found!")

client.close()

