"""
Threaded webcam capture module.
Runs frame grabbing on a separate thread to minimize latency.
"""

import cv2
import threading
import queue
import time


class Camera:
    """
    Threaded camera capture that continuously grabs frames
    and puts them in a queue for processing.
    """

    def __init__(self, camera_index=0, width=1280, height=720,
                 fps=30, queue_size=2):
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.fps = fps
        self.frame_queue = queue.Queue(maxsize=queue_size)
        self._stop_event = threading.Event()
        self._thread = None
        self.cap = None
        self.is_opened = False
        self.actual_fps = 0
        self._frame_count = 0
        self._fps_timer = time.time()

    def start(self):
        """Initialize camera and start capture thread."""
        self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            # Fallback without DirectShow
            self.cap = cv2.VideoCapture(self.camera_index)

        if not self.cap.isOpened():
            raise RuntimeError(
                f"Could not open camera at index {self.camera_index}. "
                "Please check your webcam connection."
            )

        # Configure camera
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.cap.set(cv2.CAP_PROP_FPS, self.fps)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        # Read actual resolution
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        self.is_opened = True
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()
        return self

    def _capture_loop(self):
        """Continuously capture frames in background thread."""
        while not self._stop_event.is_set():
            ret, frame = self.cap.read()
            if not ret:
                time.sleep(0.01)
                continue

            # Flip horizontally for mirror effect
            frame = cv2.flip(frame, 1)

            # Track FPS
            self._frame_count += 1
            elapsed = time.time() - self._fps_timer
            if elapsed >= 1.0:
                self.actual_fps = self._frame_count / elapsed
                self._frame_count = 0
                self._fps_timer = time.time()

            # Drop old frames to keep latency low
            if self.frame_queue.full():
                try:
                    self.frame_queue.get_nowait()
                except queue.Empty:
                    pass

            self.frame_queue.put(frame)

    def read(self):
        """
        Get the latest frame. Returns (success, frame).
        Non-blocking — returns (False, None) if no frame available.
        """
        try:
            frame = self.frame_queue.get(timeout=0.05)
            return True, frame
        except queue.Empty:
            return False, None

    def stop(self):
        """Stop the capture thread and release the camera."""
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
        if self.cap is not None:
            self.cap.release()
        self.is_opened = False

    def __enter__(self):
        return self.start()

    def __exit__(self, *args):
        self.stop()
