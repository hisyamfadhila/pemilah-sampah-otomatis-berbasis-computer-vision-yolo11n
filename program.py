import cv2
from ultralytics import YOLO
import serial
import time
import threading

# ═══════════════════════════════════════════════════════════
# KONFIGURASI (Bisa disesuaikan)
# ═══════════════════════════════════════════════════════════
MODEL_PATH = "C:\\Users\\USER\\Downloads\\run\\best.pt"
ESP32_PORT = 'COM6'          # Ganti sesuai port ESP32 Anda
BAUD_RATE = 115200
# CAMERA_INDEX = 1
CONFIDENCE_THRESHOLD = 0.5

DETECTION_DELAY = 1.0        # Delay sebelum servo bergerak (detik)
RESET_DELAY = 2.0            # Delay sebelum kembali ke 90° (detik)
SERVO_ORGANIC_ANGLE = 0      # Sudut untuk organic (derajat)
SERVO_NONORGANIC_ANGLE = 180 # Sudut untuk non-organic (derajat)
SERVO_RESET_ANGLE = 100       # Sudut posisi awal (derajat)
# ═══════════════════════════════════════════════════════════

# Load model
model = YOLO(MODEL_PATH)

# Koneksi ke ESP32
try:
    esp32 = serial.Serial(ESP32_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
    print(f"✓ Koneksi ke ESP32 di {ESP32_PORT} berhasil!")
except Exception as e:
    print(f"✗ Error: Tidak dapat terhubung ke ESP32 - {e}")
    esp32 = None

# Buka webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("✗ Error: Webcam tidak terdeteksi.")
    exit()

print("✓ Webcam siap!")
print("═" * 50)
print(f"⚙ Detection Delay: {DETECTION_DELAY}s")
print(f"⚙ Reset Delay: {RESET_DELAY}s")
print(f"⚙ Organic → {SERVO_ORGANIC_ANGLE}°")
print(f"⚙ Non-Organic → {SERVO_NONORGANIC_ANGLE}°")
print(f"⚙ Reset Position → {SERVO_RESET_ANGLE}°")
print("═" * 50)
print("Tekan 'q' untuk keluar")
print("═" * 50)

# Variabel tracking
detection_start_time = None
last_detected_class = None
servo_moved = False

def reset_servo_after_delay(delay):
    """Reset servo ke posisi awal setelah delay"""
    time.sleep(delay)
    if esp32:
        esp32.write(b"RESET\n")
        print(f"↻ [{time.strftime('%H:%M:%S')}] Servo kembali ke {SERVO_RESET_ANGLE}°")

while True:
    ret, frame = cap.read()
    if not ret:
        print("✗ Gagal membaca frame dari webcam.")
        break

    # Inference
    results = model.predict(frame, conf=CONFIDENCE_THRESHOLD)
    annotated_frame = results[0].plot()

    detected_class = None
    current_time = time.time()
    
    if len(results[0].boxes) > 0:
        # Ambil deteksi dengan confidence tertinggi
        confidences = results[0].boxes.conf.cpu().numpy()
        max_conf_idx = confidences.argmax()
        class_id = int(results[0].boxes.cls[max_conf_idx].cpu().numpy())
        class_name = results[0].names[class_id].upper()
        confidence = confidences[max_conf_idx]
        
        detected_class = class_name
        
        # Tampilkan info
        cv2.putText(annotated_frame, f"Detected: {class_name} ({confidence:.2f})", 
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Logika delay dan servo control
        if detected_class == last_detected_class:
            if detection_start_time is None:
                detection_start_time = current_time
                servo_moved = False
                print(f"⧗ [{time.strftime('%H:%M:%S')}] Mendeteksi {detected_class}...")
            
            elapsed_time = current_time - detection_start_time
            
            # Tampilkan countdown
            if elapsed_time < DETECTION_DELAY:
                countdown = DETECTION_DELAY - elapsed_time
                cv2.putText(annotated_frame, f"Moving in: {countdown:.1f}s", 
                            (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
            else:
                cv2.putText(annotated_frame, "MOVING!", 
                            (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            
            # Gerakkan servo setelah delay
            if elapsed_time >= DETECTION_DELAY and not servo_moved and esp32:
                if "ORGANIC" in detected_class and "NON" not in detected_class:
                    esp32.write(b"ORGANIC\n")
                    print(f"✓ [{time.strftime('%H:%M:%S')}] Servo → {SERVO_ORGANIC_ANGLE}° (Organic)")
                    servo_moved = True
                    threading.Thread(target=reset_servo_after_delay, 
                                   args=(RESET_DELAY,), daemon=True).start()
                    
                elif "NON" in detected_class or "INORGANIC" in detected_class:
                    esp32.write(b"NON-ORGANIC\n")
                    print(f"✓ [{time.strftime('%H:%M:%S')}] Servo → {SERVO_NONORGANIC_ANGLE}° (Non-Organic)")
                    servo_moved = True
                    threading.Thread(target=reset_servo_after_delay, 
                                   args=(RESET_DELAY,), daemon=True).start()
        else:
            # Class berubah
            detection_start_time = current_time
            last_detected_class = detected_class
            servo_moved = False
    else:
        # Tidak ada deteksi
        detection_start_time = None
        last_detected_class = None
        servo_moved = False
        cv2.putText(annotated_frame, "No detection", 
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    # Tampilkan frame
    cv2.imshow("YOLOv11 Webcam + Servo Control", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Cleanup
print("\n═" * 50)
print("Menutup program...")
cap.release()
cv2.destroyAllWindows()
if esp32:
    esp32.write(b"RESET\n")
    time.sleep(0.5)
    esp32.close()
    print("✓ Koneksi ESP32 ditutup")
print("✓ Program selesai")