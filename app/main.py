# app/main.py
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import shutil
import os
from app.core.inference import EdgeGuardInference
from app.core.datadog_client import send_metrics

app = FastAPI(title="EdgeGuard API", description="Robustness-aware AI for Edge Devices")

# 初始化推理引擎（全局单例）
infer_engine = EdgeGuardInference()

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    # 1. 保存上传的文件
    if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        raise HTTPException(status_code=400, detail="Only PNG/JPG images allowed")
    
    temp_path = f"temp_{file.filename}"
    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 2. 推理
        result = infer_engine.predict(temp_path)
        
        # 3. 上报 Datadog
        metrics = {
            "blur_score": result["blur_score"],
            "confidence": result["confidence"]
        }
        tags = [f"corruption:{result['corruption_type']}"]
        datadog_ok = send_metrics(metrics, tags)
        
        # 4. 返回结果
        result["datadog_status"] = "metrics_sent" if datadog_ok else "disabled"
        return JSONResponse(content=result)
    
    finally:
        # 清理临时文件
        if os.path.exists(temp_path):
            os.remove(temp_path)