import cv2

def test_indices():
    available = []
    for i in range(10):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW) # Use DSHOW on Windows for better device handling
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"Index {i}: WORKING")
                available.append(i)
            else:
                print(f"Index {i}: OPENED BUT NO FRAME")
            cap.release()
    return available

if __name__ == "__main__":
    print("Testing cameras 0-9...")
    test_indices()
