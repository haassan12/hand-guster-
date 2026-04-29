import cv2

def list_cameras():
    index = 0
    arr = []
    while index < 5:
        cap = cv2.VideoCapture(index)
        if cap.read()[0]:
            # Try to get the back end name or other info if possible
            # OpenCV doesn't easily give the device names on all platforms
            # but we can try to see what's available.
            print(f"Camera index {index} is available.")
            arr.append(index)
            cap.release()
        index += 1
    return arr

if __name__ == "__main__":
    print("Checking for cameras...")
    list_cameras()
