from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlmodel import Session, select
from typing import List
import os
import json
from datetime import datetime

from app.database import get_session
from app.models import User, Scan, ScanRead, AnalysisResult, AnalysisResultRead
from app.routers.auth import get_current_user
from inference import engine  # Import the AI inference engine

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload", response_model=AnalysisResultRead)
async def upload_scan(
        patient_name: str = Form(...),
        doctor_name: str = Form(...),
        file: UploadFile = File(...),
        current_user: User = Depends(get_current_user),
        session: Session = Depends(get_session),
):
    # Save uploaded image
    timestamp = int(datetime.utcnow().timestamp())
    filename = f"{timestamp}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    # Read file content for AI inference
    file_content = await file.read()
    
    with open(file_path, "wb") as buffer:
        buffer.write(file_content)

    # ✅ REAL AI INFERENCE using YOLOv8
    print(f"🔍 Running AI inference on {filename}")
    prediction = engine.predict(file_content)
    
    condition = prediction["condition"]
    confidence = prediction["confidence"]
    bounding_box = prediction["bounding_box"]
    
    print(f"✅ AI Result: {condition} (confidence: {confidence:.2%})")

    # Save scan
    scan = Scan(
        user_id=current_user.id,
        patient_name=patient_name,
        doctor_name=doctor_name,
        image_path=file_path,
    )
    session.add(scan)
    session.commit()
    session.refresh(scan)

    # Save analysis with real AI results
    analysis = AnalysisResult(
        scan_id=scan.id,
        condition_detected=condition,
        confidence_score=confidence,
        bounding_box_json=json.dumps(bounding_box),
    )
    session.add(analysis)
    session.commit()
    session.refresh(analysis)

    return analysis


@router.get("/history", response_model=List[ScanRead])
def get_history(
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user),
):
    statement = (
        select(Scan)
        .where(Scan.user_id == current_user.id)
        .order_by(Scan.id.desc())
    )
    scans = session.exec(statement).all()
    
    # Fetch analysis results for each scan and build ScanRead responses
    result = []
    for scan in scans:
        # Get the latest analysis result for this scan
        analysis_statement = (
            select(AnalysisResult)
            .where(AnalysisResult.scan_id == scan.id)
            .order_by(AnalysisResult.created_at.desc())
        )
        analysis = session.exec(analysis_statement).first()
        
        # Build ScanRead with analysis data
        scan_data = {
            "id": scan.id,
            "patient_name": scan.patient_name,
            "doctor_name": scan.doctor_name,
            "upload_date": scan.upload_date,
            "image_path": scan.image_path,
            "condition_detected": analysis.condition_detected if analysis else None,
            "confidence_score": analysis.confidence_score if analysis else None,
        }
        result.append(ScanRead(**scan_data))
    
    return result


@router.get("/{scan_id}/result", response_model=AnalysisResultRead)
def get_scan_result(
        scan_id: int,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user),
):
    scan = session.get(Scan, scan_id)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    if scan.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    statement = select(AnalysisResult).where(AnalysisResult.scan_id == scan_id)
    result = session.exec(statement).first()

    if not result:
        raise HTTPException(status_code=404, detail="Result not found")

    return result


@router.get("/stats/overview")
def get_statistics(
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user),
):
    """Get overview statistics for the current user's scans"""
    from datetime import timedelta
    
    # Get all scans for the current user
    all_scans_statement = select(Scan).where(Scan.user_id == current_user.id)
    all_scans = session.exec(all_scans_statement).all()
    
    total_scans = len(all_scans)
    
    # Count normal and abnormal cases
    normal_count = 0
    abnormal_count = 0
    
    for scan in all_scans:
        analysis_statement = (
            select(AnalysisResult)
            .where(AnalysisResult.scan_id == scan.id)
            .order_by(AnalysisResult.created_at.desc())
        )
        analysis = session.exec(analysis_statement).first()
        
        if analysis:
            condition = analysis.condition_detected.lower()
            if "normal" in condition or "no deviation" in condition:
                normal_count += 1
            else:
                abnormal_count += 1
    
    # Count scans from this week
    now = datetime.utcnow()
    week_ago = now - timedelta(days=7)
    
    this_week_statement = (
        select(Scan)
        .where(Scan.user_id == current_user.id)
        .where(Scan.upload_date >= week_ago)
    )
    this_week_scans = session.exec(this_week_statement).all()
    this_week_count = len(this_week_scans)
    
    return {
        "total_scans": total_scans,
        "normal_count": normal_count,
        "abnormal_count": abnormal_count,
        "this_week_count": this_week_count
    }

