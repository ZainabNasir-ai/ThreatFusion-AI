
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime, timezone
from bson import ObjectId
from backend.services.db import db
from backend.services.threat_correlation import find_related_threats
from ai_engine.predict import predict_threat
import re


# Initialize FastAPI
app = FastAPI(
    title="ThreatFusion AI",
    description="AI-powered Cyber Threat Intelligence Platform",
    version="1.0.0"
)


# Threat data structure
class Threat(BaseModel):
    threat_name: str
    threat_type: str
    severity: str
    description: str
    source: str
    status: str = "Under Analysis"


# AI prediction request structure
class ThreatPredictionRequest(BaseModel):
    description: str


# AI analysis request structure
class ThreatAnalysisRequest(BaseModel):
    description: str


# Integrated threat submission request
class IntegratedThreatRequest(BaseModel):
    threat_name: str
    severity: str
    description: str
    source: str
    status: str = "Under Analysis"


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to ThreatFusion AI!",
        "status": "Backend is running"
    }


# Database health check
@app.get("/health")
def health_check():
    try:
        db.command("ping")
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as e:
        print("DATABASE HEALTH ERROR:", repr(e))
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )


# AI threat prediction endpoint
@app.post("/predict")
def predict_threat_endpoint(request: ThreatPredictionRequest):
    try:
        result = predict_threat(request.description)

        return {
            "message": "Threat prediction completed!",
            "input": request.description,
            "predicted_type": result["predicted_type"],
            "confidence": result["confidence"]
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# AI threat analysis and MongoDB storage
@app.post("/analyze")
def analyze_threat(request: ThreatAnalysisRequest):
    try:
        result = predict_threat(request.description)

        analysis_data = {
            "description": request.description,
            "predicted_type": result["predicted_type"],
            "confidence": result["confidence"],
            "prediction_source": "AI prototype model",
            "created_at": datetime.now(timezone.utc)
        }

        saved_analysis = db.analysis.insert_one(analysis_data)

        return {
            "message": "Threat analysis completed and saved successfully!",
            "analysis_id": str(saved_analysis.inserted_id),
            "description": request.description,
            "predicted_type": result["predicted_type"],
            "confidence": result["confidence"],
            "created_at": analysis_data["created_at"].isoformat()
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as e:
        print("\n========== ANALYSIS SAVE ERROR ==========")
        print("Error type:", type(e).__name__)
        print("Error details:", repr(e))
        print("=========================================\n")

        raise HTTPException(
            status_code=500,
            detail="Threat analysis could not be completed."
        )


# Integrated threat submission and AI analysis
@app.post("/threats/analyze")
def submit_and_analyze_threat(request: IntegratedThreatRequest):

    # Step 1: Generate AI prediction
    try:
        prediction = predict_threat(request.description)

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as e:
        print("\n========== AI PREDICTION ERROR ==========")
        print("Error type:", type(e).__name__)
        print("Error details:", repr(e))
        print("========================================\n")

        raise HTTPException(
            status_code=500,
            detail="AI prediction could not be completed."
        )

    created_at = datetime.now(timezone.utc)

    # Step 2: Prepare threat record
    threat_data = {
        "threat_name": request.threat_name,
        "threat_type": prediction["predicted_type"],
        "severity": request.severity,
        "description": request.description,
        "source": request.source,
        "status": request.status,
        "created_at": created_at
    }

    # Step 3: Save threat in MongoDB
    try:
        saved_threat = db.threats.insert_one(threat_data)

        print("Threat saved successfully:", saved_threat.inserted_id)

    except Exception as e:
        print("\n========== THREAT SAVE ERROR ==========")
        print("Error type:", type(e).__name__)
        print("Error details:", repr(e))
        print("=======================================\n")

        raise HTTPException(
            status_code=500,
            detail="Threat could not be saved."
        )

    threat_id = str(saved_threat.inserted_id)

    # Step 4: Prepare linked AI analysis
    analysis_data = {
        "threat_id": threat_id,
        "description": request.description,
        "predicted_type": prediction["predicted_type"],
        "confidence": prediction["confidence"],
        "prediction_source": "AI prototype model",
        "created_at": created_at
    }

    # Step 5: Save analysis in MongoDB
    try:
        saved_analysis = db.analysis.insert_one(analysis_data)

        print("Analysis saved successfully:", saved_analysis.inserted_id)

    except Exception as e:
        print("\n========== LINKED ANALYSIS SAVE ERROR ==========")
        print("Error type:", type(e).__name__)
        print("Error details:", repr(e))
        print("===============================================\n")

        # Attempt rollback
        try:
            db.threats.delete_one({"_id": saved_threat.inserted_id})
            print("Threat rollback completed.")

        except Exception as rollback_error:
            print("ROLLBACK ERROR:", repr(rollback_error))

        raise HTTPException(
            status_code=500,
            detail="AI analysis could not be saved."
        )

    # Step 6: Return both saved record IDs
    return {
        "message": "Threat submitted and analyzed successfully!",
        "threat_id": threat_id,
        "analysis_id": str(saved_analysis.inserted_id),
        "threat_name": request.threat_name,
        "predicted_type": prediction["predicted_type"],
        "severity": request.severity,
        "confidence": prediction["confidence"],
        "status": request.status,
        "created_at": created_at.isoformat()
    }


# Get and filter all threats
@app.get("/threats")
def get_threats(
    search: str = None,
    severity: str = None,
    threat_type: str = None
):
    filters = {}

    if search:
        filters["threat_name"] = {
            "$regex": re.escape(search),
            "$options": "i"
        }

    if severity:
        filters["severity"] = {
            "$regex": f"^{re.escape(severity)}$",
            "$options": "i"
        }

    if threat_type:
        filters["threat_type"] = {
            "$regex": f"^{re.escape(threat_type)}$",
            "$options": "i"
        }

    threats = list(db.threats.find(filters))

    for threat in threats:
        threat["_id"] = str(threat["_id"])

    return {
        "total_threats": len(threats),
        "threats": threats
    }


# Find related threats using TF-IDF and shared indicators
@app.get("/threats/{threat_id}/related")
def get_related_threats(threat_id: str):

    # Validate the supplied ID
    if not ObjectId.is_valid(threat_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid threat ID"
        )

    try:
        # Retrieve the selected threat
        target_threat = db.threats.find_one({
            "_id": ObjectId(threat_id)
        })

        if not target_threat:
            raise HTTPException(
                status_code=404,
                detail="Threat not found"
            )

        # Retrieve other threat records
        all_threats = list(db.threats.find())

        # Run the correlation engine
        related = find_related_threats(
            target_threat,
            all_threats
        )

        return {
            "message": "Threat correlation completed successfully!",
            "target_threat_id": threat_id,
            "target_threat_name": target_threat.get(
                "threat_name", "Unknown"
            ),
            "total_related_threats": len(related),
            "related_threats": related
        }

    except HTTPException:
        raise

    except Exception as e:
        print("\n========== THREAT CORRELATION ERROR ==========")
        print("Error type:", type(e).__name__)
        print("Error details:", repr(e))
        print("===============================================\n")

        raise HTTPException(
            status_code=500,
            detail="Threat correlation could not be completed."
        )


# Add a new threat manually
@app.post("/threats")
def add_threat(threat: Threat):
    try:
        threat_data = threat.model_dump()
        threat_data["created_at"] = datetime.now(timezone.utc)

        result = db.threats.insert_one(threat_data)

        return {
            "message": "Threat added successfully!",
            "threat_id": str(result.inserted_id)
        }

    except Exception as e:
        print("MANUAL THREAT SAVE ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="Threat could not be added."
        )


# Get one threat by ID
@app.get("/threats/{threat_id}")
def get_threat(threat_id: str):
    if not ObjectId.is_valid(threat_id):
        raise HTTPException(status_code=400, detail="Invalid threat ID")

    threat = db.threats.find_one({"_id": ObjectId(threat_id)})

    if not threat:
        raise HTTPException(status_code=404, detail="Threat not found")

    threat["_id"] = str(threat["_id"])

    return threat


# Update an existing threat
@app.put("/threats/{threat_id}")
def update_threat(threat_id: str, threat: Threat):
    if not ObjectId.is_valid(threat_id):
        raise HTTPException(status_code=400, detail="Invalid threat ID")

    threat_data = threat.model_dump()
    threat_data["updated_at"] = datetime.now(timezone.utc)

    result = db.threats.update_one(
        {"_id": ObjectId(threat_id)},
        {"$set": threat_data}
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Threat not found")

    return {
        "message": "Threat updated successfully!",
        "threat_id": threat_id
    }


# Delete an existing threat
@app.delete("/threats/{threat_id}")
def delete_threat(threat_id: str):
    if not ObjectId.is_valid(threat_id):
        raise HTTPException(status_code=400, detail="Invalid threat ID")

    result = db.threats.delete_one({"_id": ObjectId(threat_id)})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Threat not found")

    return {
        "message": "Threat deleted successfully!",
        "threat_id": threat_id
    }


# Get all saved AI analyses
@app.get("/analyses")
def get_analyses():
    analyses = list(db.analysis.find().sort("created_at", -1))

    for analysis in analyses:
        analysis["_id"] = str(analysis["_id"])

    return {
        "total_analyses": len(analyses),
        "analyses": analyses
    }


# Get one AI analysis by ID
@app.get("/analyses/{analysis_id}")
def get_analysis(analysis_id: str):
    if not ObjectId.is_valid(analysis_id):
        raise HTTPException(status_code=400, detail="Invalid analysis ID")

    analysis = db.analysis.find_one({"_id": ObjectId(analysis_id)})

    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    analysis["_id"] = str(analysis["_id"])

    return analysis
