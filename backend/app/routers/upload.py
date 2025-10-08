from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from typing import List
from app.services.auth_service import get_current_user
from app.services.ocr_service import DocumentOCR
from app.services.bank_statement_service import BankStatementAnalyzer
from app.database import documents_collection
from bson import ObjectId
from datetime import datetime
import shutil
import os

router = APIRouter(prefix="/upload",tags=["Document Upload"])

ocr_service = DocumentOCR()
bank_analyzer = BankStatementAnalyzer()

@router.post("/aadhar")
async def upload_aadhar(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    try:
        # Save file temporarily
        temp_path = f"temp/{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Extract information
        extracted_data = ocr_service.extract_aadhar_info(temp_path)
        
        # Save document metadata to database
        doc_data = {
            "user_id": str(current_user["_id"]),
            "document_type": "aadhar",
            "filename": file.filename,
            "extracted_data": extracted_data,
            "uploaded_at": datetime.utcnow()
        }
        result = documents_collection.insert_one(doc_data)
        
        # Clean up temp file
        os.remove(temp_path)
        
        return {
            "document_id": str(result.inserted_id),
            "extracted_data": extracted_data,
            "message": "Aadhar uploaded successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/pan")
async def upload_pan(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    try:
        temp_path = f"temp/{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        extracted_data = ocr_service.extract_pan_info(temp_path)
        
        doc_data = {
            "user_id": str(current_user["_id"]),
            "document_type": "pan",
            "filename": file.filename,
            "extracted_data": extracted_data,
            "uploaded_at": datetime.utcnow()
        }
        result = documents_collection.insert_one(doc_data)
        
        os.remove(temp_path)
        
        return {
            "document_id": str(result.inserted_id),
            "extracted_data": extracted_data,
            "message": "PAN uploaded successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/bank-statements")
async def upload_combined_bank_statement(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    try:
        # Save the uploaded file temporarily
        temp_path = f"temp/{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extract transaction data from the combined PDF
        extracted_data = bank_analyzer.extract_transactions_from_pdf(temp_path)

        # Save document metadata to database
        doc_data = {
            "user_id": str(current_user["_id"]),
            "document_type": "bank_statement_combined",
            "filename": file.filename,
            "extracted_data": extracted_data,
            "uploaded_at": datetime.utcnow()
        }
        result = documents_collection.insert_one(doc_data)

        # Analyze the extracted transactions
        analysis = bank_analyzer.analyze_bank_statements([extracted_data])

        # Clean up the temporary file
        os.remove(temp_path)

        return {
            "document_id": str(result.inserted_id),
            "analysis": analysis,
            "message": "Combined bank statement uploaded and analyzed successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/my-documents")
async def get_my_documents(current_user: dict = Depends(get_current_user)):
    try:
        documents = list(documents_collection.find(
            {"user_id": str(current_user["_id"])}
        ))
        
        for doc in documents:
            doc["_id"] = str(doc["_id"])
        
        return {"documents": documents}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))