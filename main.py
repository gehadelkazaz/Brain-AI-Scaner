from flask import Flask, request, jsonify
from flask_cors import CORS
import tensorflow as tf
from tensorflow.keras.preprocessing import image
import numpy as np
import io
from PIL import Image

app = Flask(__name__)
CORS(app) # مهم جداً عشان الـ React يقدر يكلم السيرفر من غير مشاكل (CORS Errors)

# 1. تحميل الموديل اللي حفظناه
model = tf.keras.models.load_model('Brain_aimodel.h5')

# 2. تعريف الفئات بنفس الترتيب اللي طلعلك في النوت بوك
class_names = {
    0: 'Glioma Tumor',
    1: 'Meningioma Tumor',
    2: 'No Tumor (سليم)',
    3: 'Pituitary Tumor'
}

# 3. دالة معالجة الصورة قبل ما تدخل للموديل
def prepare_image(img):
    # تغيير مقاس الصورة لنفس المقاس اللي الموديل اتدرب عليه
    img = img.resize((150, 150))
    img_array = image.img_to_array(img)
    
    # ملحوظة: لو الموديل النهائي بتاعك اتدرب بـ rescale=1./255، شيل الـ # من السطر اللي تحت
    # img_array = img_array / 255.0 
    
    img_array = np.expand_dims(img_array, axis=0) # إضافة بُعد جديد للـ Batch
    return img_array

# 4. عمل الـ Endpoint اللي هتستقبل الصورة
@app.route('/predict', methods=['POST'])
def predict_tumor():
    if 'file' not in request.files:
        return jsonify({'error': 'لم يتم إرسال أي صورة'}), 400
        
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'لم يتم اختيار صورة'}), 400

    try:
        # قراءة الصورة من الـ Request مباشرة بدون حفظها على الهارد
        img = Image.open(io.BytesIO(file.read())).convert('RGB')
        
        # تجهيز الصورة
        processed_img = prepare_image(img)
        
        # التوقع
        predictions = model.predict(processed_img)
        predicted_class_index = np.argmax(predictions, axis=1)[0]
        confidence = np.max(predictions) * 100
        
        # النتيجة النهائية
        result = {
            'diagnosis': class_names[predicted_class_index],
            'confidence': f"{confidence:.2f}%"
        }
        
        return jsonify(result), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# تشغيل السيرفر
if __name__ == '__main__':
    # السيرفر هيشتغل على بورت 5000
    app.run(host='0.0.0.0', port=5000, debug=True)