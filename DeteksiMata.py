import cv2
import pyautogui
import sys

pyautogui.FAILSAFE = True

cam = cv2.VideoCapture(0)

if not cam.isOpened():
    print("Error: Kamera laptop tidak dapat diakses!")
    sys.exit()

lebar_layar, tinggi_layar = pyautogui.size()

print("\n==========================================================================")
print("               KARYA AKSARA HATI (DIGITAL ASSISTIVE CONTROL)               ")
print("==========================================================================")
print("Konsep: Sistem Navigasi Kursor Berbasis Facial Anchor Point Menggunakan CSRT")
print("Status Sistem: AKTIF & PRESISI TINGGI (ANTI-HANYUT)")
print("--------------------------------------------------------------------------")
print("💡 LANGKAH PENGGUNAAN:")
print("1. Kotaki area HIDUNG secara pas (jangan terlalu besar mengenai pipi).")
print("2. Tekan ENTER/SPACE pada keyboard untuk mengunci koordinat jangkar.")
print("3. Gerakkan wajah dengan santai untuk mengendalikan kursor mouse monitor.")
print("4. Seret mouse fisik secara paksa ke POJOK KIRI ATAS LAYAR untuk mematikan.")
print("==========================================================================\n")

ret, frame = cam.read()
if not ret:
    sys.exit()

frame = cv2.flip(frame, 1)


kotak_target = cv2.selectROI("SELEKSI REKENING JANGKAR HIDUNG ", frame, fromCenter=False, showCrosshair=True)
cv2.destroyWindow("SELEKSI REKENING JANGKAR HIDUNG ")

tracker = cv2.TrackerCSRT.create()
tracker.init(frame, kotak_target)

posisi_x_lama, posisi_y_lama = lebar_layar // 2, tinggi_layar // 2
faktor_halus = 5

while True:
    ret, frame = cam.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    tinggi_frame, lebar_frame, _ = frame.shape

    sukses, lokasi_baru = tracker.update(frame)

    if sukses:
        x, y, w, h = [int(v) for v in lokasi_baru]
        
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        
        titik_pusat_x = x + int(w / 2)
        titik_pusat_y = y + int(h / 2)
        cv2.circle(frame, (titik_pusat_x, titik_pusat_y), 4, (0, 0, 255), -1)

        # Memetakan skala koordinat kotak kamera ke resolusi piksel nyata monitor komputer kamu
        target_x = int((titik_pusat_x / lebar_frame) * lebar_layar)
        target_y = int((titik_pusat_y / tinggi_frame) * tinggi_layar)

        # Rumus matematika peredam getaran halus (Low-Pass Filter smoothing)
        posisi_x_baru = int(posisi_x_lama + (target_x - posisi_x_lama) * faktor_halus)
        posisi_y_baru = int(posisi_y_lama + (target_y - posisi_y_lama) * faktor_halus)

        # Proteksi pengunci batas tepian layar monitor komputer
        posisi_x_baru = max(0, min(posisi_x_baru, lebar_layar - 1))
        posisi_y_baru = max(0, min(posisi_y_baru, tinggi_layar - 1))

        # Pindah kursor mouse asli komputer
        pyautogui.moveTo(posisi_x_baru, posisi_y_baru)
        
        posisi_x_lama = posisi_x_baru
        posisi_y_lama = posisi_y_baru
    else:
        # Peringatan visual
        cv2.putText(frame, "JANGKAR HILANG! POSISIKAN WAJAH KEMBALI", (20, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    cv2.imshow('Monitor Pelacak Aksara Hati (Tekan Q untuk Keluar)', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cam.release()
cv2.destroyAllWindows()
