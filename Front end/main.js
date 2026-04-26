// تعريف العناصر
const fileInput = document.getElementById('fileInput');
const uploadZone = document.getElementById('uploadZone');
const browseBtn = document.getElementById('browseBtn');
const analyzeBtn = document.getElementById('analyzeBtn');
const loadingMsg = document.getElementById('loadingMsg');
const resultOutput = document.getElementById('resultOutput');
const previewContainer = document.getElementById('previewContainer');
const imagePreview = document.getElementById('imagePreview');
const resultType = document.getElementById('resultType');
const resultConfidence = document.getElementById('resultConfidence');

// رابط سيرفر الـ Flask (البايثون)
const API_URL = "http://127.0.0.1:5000/predict";

// التعامل مع السحب والإفلات (Drag & Drop)
uploadZone.addEventListener('dragover', (e) => { e.preventDefault(); uploadZone.classList.add('dragover'); });
uploadZone.addEventListener('dragleave', () => { uploadZone.classList.remove('dragover'); });
uploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadZone.classList.remove('dragover');
    handleFileSelect(e.dataTransfer.files[0]);
});

// التعامل مع زرار الاختيار العادي
browseBtn.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', (e) => handleFileSelect(e.target.files[0]));

// دالة التعامل مع الملف المختار
function handleFileSelect(file) {
    if (file && file.type.startsWith('image/')) {
        // إظهار المعاينة
        const reader = new FileReader();
        reader.onload = (e) => {
            imagePreview.src = e.target.result;
            previewContainer.classList.remove('d-none');
        }
        reader.readAsDataURL(file);
        
        // تفعيل زرار الفحص وإخفاء النتائج القديمة
        analyzeBtn.disabled = false;
        resultOutput.classList.add('d-none');
    } else {
        alert("الرجاء اختيار ملف صورة صالح (JPEG, PNG).");
        analyzeBtn.disabled = true;
        previewContainer.classList.add('d-none');
    }
}

// التعامل مع زرار "بدء الفحص" (الاتصال بالسيرفر)
analyzeBtn.addEventListener('click', async () => {
    const file = fileInput.files[0];
    if (!file) return;

    // إظهار اللودينج وإخفاء الأزرار والنتائج
    loadingMsg.classList.remove('d-none');
    resultOutput.classList.add('d-none');
    analyzeBtn.disabled = true;
    browseBtn.disabled = true;

    // تجهيز البيانات لإرسالها في صندوق FormData
    const formData = new FormData();
    formData.append("file", file);

    try {
        // الاتصال الحقيقي بسيرفر البايثون
        const response = await fetch(API_URL, {
            method: "POST",
            body: formData
        });

        if (!response.ok) throw new Error("السيرفر لا يستجيب.");

        const data = await response.json();

        // طباعة النتائج الحقيقية في الواجهة (استخدمنا diagnosis بدل prediction)
        resultType.textContent = data.diagnosis; 
        resultConfidence.textContent = data.confidence; // شلنا الـ % الزيادة

        // تلوين النتيجة لو سليم أخضر، لو ورم أحمر
        // بنستخدم includes عشان السيرفر بيبعت كلمة 'No Tumor (سليم)'
        if (data.diagnosis.includes("No Tumor")) {
            resultType.classList.remove('text-red-700');
            resultType.classList.add('text-green-700');
        } else {
            resultType.classList.remove('text-green-700');
            resultType.classList.add('text-red-700');
        }

        // إظهار مربع النتائج
        resultOutput.classList.remove('d-none');

    } catch (error) {
        console.error("Error:", error);
        alert("حدث خطأ في الاتصال بالسيرفر. تأكد أن سيرفر الـ AI شغال في الـ Terminal.");
    } finally {
        // إعادة الأزرار لطبيعتها
        loadingMsg.classList.add('d-none');
        analyzeBtn.disabled = false;
        browseBtn.disabled = false;
    }
});