# backend/app/routers/predict.py - FIXED VERSION

from fastapi import APIRouter, Depends, HTTPException
from app.models.application import LoanApplication
from app.services.auth_service import get_current_user
from app.services.ml_service import LoanPredictionService
from app.database import applications_collection, predictions_collection
from datetime import datetime
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/predict", tags=["Prediction"])

ml_service = LoanPredictionService()

@router.post("/loan-eligibility")
async def predict_loan_eligibility(
    application: LoanApplication,
    current_user: dict = Depends(get_current_user)
):
    try:
        logger.info(f"Received loan application from user: {current_user['email']}")
        
        # Convert application to dict
        application_dict = application.dict()
        logger.info(f"Application data: {application_dict}")
        
        # Save application to database
        application_data = {
            "user_id": str(current_user["_id"]),
            "application_data": application_dict,
            "status": "processing",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        try:
            app_result = applications_collection.insert_one(application_data)
            application_id = str(app_result.inserted_id)
            logger.info(f"Application saved with ID: {application_id}")
        except Exception as e:
            logger.error(f"Error saving application: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to save application: {str(e)}")
        
        # Make prediction
        try:
            prediction_result = ml_service.predict(application_dict)
            logger.info(f"Prediction result: {prediction_result}")
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}", exc_info=True)
            # Update application status to failed
            applications_collection.update_one(
                {"_id": ObjectId(application_id)},
                {"$set": {"status": "failed", "error": str(e)}}
            )
            raise HTTPException(
                status_code=500, 
                detail=f"Prediction failed: {str(e)}"
            )
        
        # Save prediction
        try:
            prediction_data = {
                "application_id": application_id,
                "user_id": str(current_user["_id"]),
                "prediction": prediction_result["prediction"],
                "probability": prediction_result["probability"],
                "confidence": prediction_result["confidence"],
                "explanation": prediction_result["explanation"],
                "created_at": datetime.utcnow()
            }
            pred_result = predictions_collection.insert_one(prediction_data)
            logger.info(f"Prediction saved with ID: {str(pred_result.inserted_id)}")
        except Exception as e:
            logger.error(f"Error saving prediction: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to save prediction: {str(e)}")
        
        # Update application status
        try:
            applications_collection.update_one(
                {"_id": ObjectId(application_id)},
                {"$set": {
                    "status": "completed",
                    "prediction_id": str(pred_result.inserted_id),
                    "updated_at": datetime.utcnow()
                }}
            )
        except Exception as e:
            logger.warning(f"Error updating application status: {str(e)}")
        
        return {
            "application_id": application_id,
            "prediction_id": str(pred_result.inserted_id),
            **prediction_result
        }
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Unexpected error in predict endpoint: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500, 
            detail=f"An unexpected error occurred: {str(e)}"
        )

@router.get("/my-applications")
async def get_my_applications(current_user: dict = Depends(get_current_user)):
    try:
        applications = list(applications_collection.find(
            {"user_id": str(current_user["_id"])}
        ).sort("created_at", -1))
        
        for app in applications:
            app["_id"] = str(app["_id"])
            if "prediction_id" in app:
                try:
                    prediction = predictions_collection.find_one(
                        {"_id": ObjectId(app["prediction_id"])}
                    )
                    if prediction:
                        prediction["_id"] = str(prediction["_id"])
                        app["prediction"] = prediction
                except Exception as e:
                    logger.warning(f"Error fetching prediction: {str(e)}")
        
        return {"applications": applications}
    except Exception as e:
        logger.error(f"Error fetching applications: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/application/{application_id}")
async def get_application(
    application_id: str,
    current_user: dict = Depends(get_current_user)
):
    try:
        application = applications_collection.find_one({
            "_id": ObjectId(application_id),
            "user_id": str(current_user["_id"])
        })
        
        if not application:
            raise HTTPException(status_code=404, detail="Application not found")
        
        application["_id"] = str(application["_id"])
        
        if "prediction_id" in application:
            try:
                prediction = predictions_collection.find_one(
                    {"_id": ObjectId(application["prediction_id"])}
                )
                if prediction:
                    prediction["_id"] = str(prediction["_id"])
                    application["prediction"] = prediction
            except Exception as e:
                logger.warning(f"Error fetching prediction: {str(e)}")
        
        return application
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching application: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))