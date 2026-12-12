from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from PIL import Image

import tempfile
import os
import requests

from dotenv import load_dotenv


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

AIORNOT_API_KEY = os.getenv("AIORNOT_API_KEY")


if not AIORNOT_API_KEY:

    print("WARNING: AIORNOT_API_KEY not found in .env")


# ==========================================
# FASTAPI
# ==========================================

app = FastAPI(
    title="AI Image Analyser API",
    version="3.0"
)


# ==========================================
# CORS
# ==========================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# ==========================================
# HOME
# ==========================================

@app.get("/")
def home():

    return {
        "message": "AI Image Analyser API is running",
        "status": "OK"
    }


# ==========================================
# HEALTH
# ==========================================

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


# ==========================================
# AI OR NOT API
# ==========================================

def check_ai_or_not(image_path):

    if not AIORNOT_API_KEY:

        raise HTTPException(
            status_code=500,
            detail="AIORNOT_API_KEY is missing."
        )


    url = "https://api.aiornot.com/v2/image/sync"


    headers = {
        "Authorization": f"Bearer {AIORNOT_API_KEY}"
    }


    try:

        with open(image_path, "rb") as image_file:

            files = {
                "image": image_file
            }

            response = requests.post(
                url,
                headers=headers,
                files=files,
                timeout=60
            )


        # ==================================
        # API ERROR
        # ==================================

        if response.status_code != 200:

            raise HTTPException(
                status_code=response.status_code,
                detail=response.text
            )


        # ==================================
        # API RESPONSE
        # ==================================

        return response.json()


    except requests.exceptions.Timeout:

        raise HTTPException(
            status_code=504,
            detail="AI or Not API request timed out."
        )


    except requests.exceptions.RequestException as e:

        raise HTTPException(
            status_code=502,
            detail=f"AI or Not API error: {str(e)}"
        )


# ==========================================
# PREDICT
# ==========================================

@app.post("/predict")
async def predict(file: UploadFile = File(...)):


    # ======================================
    # ALLOWED FILE TYPES
    # ======================================

    allowed_types = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]


    if file.content_type not in allowed_types:

        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP images are supported."
        )


    # ======================================
    # READ FILE
    # ======================================

    contents = await file.read()


    if not contents:

        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )


    temp_path = None


    try:

        # ==================================
        # TEMPORARY IMAGE
        # ==================================

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".jpg"
        ) as temp_file:

            temp_file.write(contents)

            temp_path = temp_file.name


        # ==================================
        # VERIFY IMAGE
        # ==================================

        try:

            image = Image.open(temp_path)

            image.verify()

        except Exception:

            raise HTTPException(
                status_code=400,
                detail="Invalid image file."
            )


        # ==================================
        # AI OR NOT
        # ==================================

        result = check_ai_or_not(
            temp_path
        )


        # ==================================
        # RETURN RESULT
        # ==================================

        return {
            "filename": file.filename,
            "detector": "AI or Not",
            "result": result
        }


    finally:

        # ==================================
        # DELETE TEMPORARY FILE
        # ==================================

        if (
            temp_path
            and os.path.exists(temp_path)
        ):

            os.remove(temp_path)