import subprocess
import cv2
import time
import psutil
from hands_vision import HandTrackingModule as htm

wCam, hCam = 640, 480

cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)
overlayList = []

pTime = 0

detector = htm.handDetector(detectionCon=0.75, maxHands=1)
totalFingers = 0


def is_process_running(process_name):
    # Проходим по всем процессам
    for process in psutil.process_iter(['name']):
        try:
            if process.info['name'].lower() == process_name.lower():
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return False


def main():
    while True:
        success, img = cap.read()
        if not success:
            print("Не удалось получить изображение с камеры")
            continue

        img = cv2.flip(img, 1)
        img = detector.findHands(img)
        lmList, bbox = detector.findPosition(img, draw=False)

        if lmList:
            fingersUp = detector.fingersUp()
            totalFingers = fingersUp.count(1)

            # Жест: все пальцы кроме большого и мизинца (запуск VS Code)
            if (fingersUp[0] == 0 and fingersUp[1] == 1 and
                    fingersUp[2] == 1 and fingersUp[3] == 1 and fingersUp[4] == 0):
                if not is_process_running("Code.exe"):
                    try:
                        subprocess.Popen([
                            "C:\\Users\\Corsair\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe",
                        ], shell=True)
                        print("VS Code запущен")
                        time.sleep(9)
                    except Exception as e:
                        print(f"Ошибка запуска VS Code: {e}")

            # Жест: все пальцы подняты кроме большого (запуск PyCharm)
            if (fingersUp[0] == 0 and fingersUp[1] == 1 and
                    fingersUp[2] == 1 and fingersUp[3] == 1 and fingersUp[4] == 1):
                if not is_process_running("pycharm64.exe"):
                    try:
                        subprocess.Popen([
                            "D:\\PyCharm 2025.2.1.1\\bin\\pycharm64.exe",
                        ], shell=True)
                        print("PyCharm запущен")
                        time.sleep(9)
                    except Exception as e:
                        print(f"Ошибка запуска PyCharm: {e}")

        # Показываем изображение (раскомментируйте если нужно видеть)
        # cv2.imshow("Image", img)
        # if cv2.waitKey(1) & 0xFF == ord('q'):
        #     break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Программа остановлена пользователем")
    finally:
        cap.release()
        cv2.destroyAllWindows()