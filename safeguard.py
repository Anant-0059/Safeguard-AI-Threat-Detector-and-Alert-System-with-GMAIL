import cv2
import math
import time
import boto3
import google.generativeai as genai
from ultralytics import YOLO
import cvzone
from PIL import Image

# --- 1. CONFIGURATION (PASTE YOUR KEYS HERE) ---
AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
REGION_NAME = os.getenv("AWS_REGION")

# The Topic ARN you just fixed:
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN")

# Your Google AI Key:
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=GOOGLE_API_KEY)

# --- 2. SETUP CLIENTS ---
s3 = boto3.client('s3', aws_access_key_id=AWS_ACCESS_KEY, aws_secret_access_key=AWS_SECRET_KEY, region_name=REGION_NAME)
sns = boto3.client('sns', aws_access_key_id=AWS_ACCESS_KEY, aws_secret_access_key=AWS_SECRET_KEY, region_name=REGION_NAME)
model = YOLO("yolov8n.pt")

# Your Bucket Name (The unique one you created earlier)
BUCKET_NAME = os.getenv("S3_BUCKET_NAME")

# --- 3. THE BRAIN (Gemini Function) ---
def get_security_analysis(image_path):
    print("🧠 Gemini is thinking...")
    try:
        gemini_model = genai.GenerativeModel('gemini-1.5-flash')
        img = Image.open(image_path)
        prompt = "You are a Security Officer. Analyze this image. Identify the potential threat (weapon/fire) and write a 3-sentence incident report for the authorities. Be professional and urgent."
        response = gemini_model.generate_content([prompt, img])
        return response.text
    except Exception as e:
        return f"AI Analysis Failed: {e}"

# --- 4. MAIN LOOP ---
cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)
classNames = ["person", "bicycle", "car", "motorbike", "aeroplane", "bus", "train", "truck", "boat",
              "traffic light", "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat",
              "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella",
              "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard", "sports ball", "kite", "baseball bat",
              "baseball glove", "skateboard", "surfboard", "tennis racket", "bottle", "wine glass", "cup",
              "fork", "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange", "broccoli",
              "carrot", "hot dog", "pizza", "donut", "cake", "chair", "sofa", "pottedplant", "bed",
              "diningtable", "toilet", "tvmonitor", "laptop", "mouse", "remote", "keyboard", "cell phone",
              "microwave", "oven", "toaster", "sink", "refrigerator", "book", "clock", "vase", "scissors",
              "teddy bear", "hair drier", "toothbrush"]

last_alert_time = 0
alert_cooldown = 20  # Wait 20s between alerts

while True:
    success, img = cap.read()
    if not success: break

    results = model(img, stream=True)
    threat_detected = False
    detected_object = ""

    for r in results:
        boxes = r.boxes
        for box in boxes:
            x1, y1, x2, y2 = int(box.xyxy[0][0]), int(box.xyxy[0][1]), int(box.xyxy[0][2]), int(box.xyxy[0][3])
            conf = math.ceil((box.conf[0] * 100)) / 100
            cls = int(box.cls[0])
            currentClass = classNames[cls]

            if conf > 0.5:
                # DETECT THREATS
                if currentClass in ["scissors", "knife", "cell phone"]: 
                    threat_detected = True
                    detected_object = currentClass
                    cvzone.cornerRect(img, (x1, y1, x2-x1, y2-y1), l=9, rt=5, colorR=(0, 0, 255))
                    cvzone.putTextRect(img, f'THREAT: {currentClass}', (max(0, x1), max(35, y1)), scale=2, thickness=2, colorR=(0, 0, 255))
                else:
                    cvzone.cornerRect(img, (x1, y1, x2-x1, y2-y1), l=9, rt=5, colorR=(0, 255, 0))

    # --- ACTION SEQUENCE ---
    if threat_detected and (time.time() - last_alert_time > alert_cooldown):
        last_alert_time = time.time()
        print(f"🚨 ALERT! {detected_object} detected.")
        
        # 1. Save Image
        img_name = "incident.jpg"
        cv2.imwrite(img_name, img)
        
        # 2. ASK GEMINI (The Brain)
        ai_report = get_security_analysis(img_name)
        print(f"📝 AI Report: {ai_report}")

        # 3. Upload to Cloud
        s3.upload_file(img_name, BUCKET_NAME, img_name)
        
        # 4. Send Email with AI Report
        msg_body = f"SECURITY ALERT: {detected_object} detected.\n\nAI ANALYSIS:\n{ai_report}\n\nEvidence uploaded to S3."
        sns.publish(TopicArn=SNS_TOPIC_ARN, Message=msg_body, Subject="⚠️ AI Security Report")
        print("✅ Full Report Sent!")

    cv2.imshow("SafeGuard AI", img)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()