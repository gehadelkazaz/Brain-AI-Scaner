from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import numpy as np
from tensorflow.keras.models import load_model
from PIL import Image
import io

# 1. تهيئة السيرفر وتسميته
app = FastAPI(title=" Brain Tumor API")

# 2. السماح للواجهة الأمامية (Front-end) إنها تتصل بالسيرفر بدون مشاكل أمنية (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. تحميل الموديل الذكي بتاعنا
print("⏳ Loading Model...")
model = load_model('brain_tumor_model.h5')
print("✅ Model Loaded Successfully!")

# 4. أسماء الأورام بنفس الترتيب الأبجدي اللي الموديل اتدرب عليه
CLASS_NAMES = ["glioma_tumor", "meningioma_tumor", "no_tumor", "pituitary_tumor"]

# 5. دالة لتجهيز الصورة (لازم نصغرها لـ 150x150 زي ما عملنا وقت التدريب)
def preprocess_image(image_bytes):
    img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    img = img.resize((150, 150))
    img_array = np.array(img)
    
    # تحويل الصورة لمصفوفة يقدر الموديل يفهمها
    img_array = np.expand_dims(img_array, axis=0)
    return img_array

# 6. المسار (Endpoint) اللي هيستقبل الصورة من الموقع ويرد بالتشخيص
@app.post("/predict")
async def predict_tumor(file: UploadFile = File(...)):
    # قراءة الصورة اللي المريض أو الدكتور رفعها
    image_bytes = await file.read()
    
    # تجهيز الصورة
    processed_image = preprocess_image(image_bytes)
    
    # الموديل يتوقع النتيجة
    predictions = model.predict(processed_image)
    
    # تحديد أعلى نسبة ورم الموديل توقعها
    predicted_class_index = np.argmax(predictions[0])
    confidence = np.max(predictions[0])
    
    # إرسال النتيجة النهائية في شكل JSON
    return {
        "filename": file.filename,
        "prediction": CLASS_NAMES[predicted_class_index],
        "confidence": round(float(confidence) * 100, 2) # النتيجة كنسبة مئوية
    }

# تشغيل السيرفر
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)