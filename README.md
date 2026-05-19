# Pemilah Sampah Otomatis Berbasis Computer Vision YOLO11n

Program ini adalah sistem pemilah sampah otomatis berbasis computer vision menggunakan model YOLO dari Ultralytics. Program membaca gambar dari webcam, mendeteksi jenis sampah organik atau non-organik, lalu mengirim perintah ke ESP32 melalui komunikasi serial untuk menggerakkan servo pemilah.

## Fitur

- Deteksi objek secara real-time dari webcam.
- Klasifikasi sampah organik dan non-organik menggunakan model YOLO.
- Kontrol servo melalui ESP32 menggunakan komunikasi serial.
- Delay deteksi sebelum servo bergerak agar hasil deteksi lebih stabil.
- Reset posisi servo otomatis setelah pemilahan.
- Tampilan frame webcam dengan anotasi hasil deteksi dan status pergerakan servo.

## Kebutuhan

### Perangkat Keras

- Laptop/PC dengan webcam.
- ESP32.
- Servo motor.
- Kabel USB untuk ESP32.
- Mekanisme pemilah sampah.

### Perangkat Lunak

- Python 3.9 atau lebih baru.
- OpenCV.
- Ultralytics YOLO.
- PySerial.
- Model YOLO hasil training, misalnya `best.pt`.

## Instalasi

1. Clone repository ini:

   ```bash
   git clone <url-repository>
   cd pemilah-sampah-otomatis-berbasis-computer-vision-yolo11n
   ```

2. Install dependency Python:

   ```bash
   pip install opencv-python ultralytics pyserial
   ```

3. Pastikan file model YOLO tersedia di komputer Anda.

4. Sesuaikan konfigurasi pada [program.py](program.py):

   ```python
   MODEL_PATH = "C:\\Users\\USER\\Downloads\\run\\best.pt"
   ESP32_PORT = 'COM6'
   BAUD_RATE = 115200
   CONFIDENCE_THRESHOLD = 0.5
   ```

## Cara Menjalankan

Jalankan program dengan perintah:

```bash
python program.py
```

Setelah program berjalan:

- Webcam akan menampilkan hasil deteksi secara real-time.
- Jika objek organik terdeteksi stabil, program mengirim perintah `ORGANIC` ke ESP32.
- Jika objek non-organik terdeteksi stabil, program mengirim perintah `NON-ORGANIC` ke ESP32.
- Setelah beberapa detik, program mengirim perintah `RESET` agar servo kembali ke posisi awal.
- Tekan tombol `q` untuk keluar dari program.

## Konfigurasi Utama

| Variabel | Fungsi |
| --- | --- |
| `MODEL_PATH` | Lokasi file model YOLO `.pt`. |
| `ESP32_PORT` | Port serial ESP32, misalnya `COM6` di Windows. |
| `BAUD_RATE` | Baud rate komunikasi serial. |
| `CONFIDENCE_THRESHOLD` | Nilai minimum confidence deteksi. |
| `DETECTION_DELAY` | Waktu tunggu sebelum servo bergerak. |
| `RESET_DELAY` | Waktu tunggu sebelum servo kembali ke posisi awal. |
| `SERVO_ORGANIC_ANGLE` | Sudut servo untuk sampah organik. |
| `SERVO_NONORGANIC_ANGLE` | Sudut servo untuk sampah non-organik. |
| `SERVO_RESET_ANGLE` | Sudut awal/reset servo. |

## Format Perintah Serial ke ESP32

Program mengirim perintah berikut ke ESP32:

| Perintah | Keterangan |
| --- | --- |
| `ORGANIC` | Menggerakkan servo ke arah sampah organik. |
| `NON-ORGANIC` | Menggerakkan servo ke arah sampah non-organik. |
| `RESET` | Mengembalikan servo ke posisi awal. |

ESP32 perlu diprogram untuk membaca perintah serial tersebut dan menggerakkan servo sesuai sudut yang ditentukan.

## Struktur File

```text
.
├── program.py
└── README.md
```

## Catatan

- Pastikan ESP32 sudah terhubung sebelum menjalankan program.
- Pastikan `ESP32_PORT` sesuai dengan port yang terdeteksi di komputer.
- Pastikan webcam tidak sedang digunakan aplikasi lain.
- File model `best.pt` tidak disertakan jika ukurannya besar atau berada di luar folder proyek.

## Lisensi

Proyek ini dapat digunakan untuk pembelajaran dan pengembangan sistem pemilah sampah otomatis berbasis computer vision.
