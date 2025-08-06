import numpy as np
import sys
import time
import serial
import cv2

# Serial connection to Arduino
arduino = serial.Serial('COM6', 9600)
time.sleep(2)  # Wait for initialization
print("Initialized")

# Define directions
directions = {
    1: "Left Back",
    2: "Backward",
    3: "Backward Right",
    4: "Left",
    5: "Stay Still",
    6: "Right",
    7: "Forward Left",
    8: "Forward",
    9: "Forward Right"
}

# Function to send direction to the Arduino
def send_direction(direction):
    print("Direction:", directions[direction])
    arduino.write(bytes([direction]))

# Compute movement direction based on QR code position and size
def compute_direction(bound, init_area=40000):
    center = (320, 240)
    curr = (bound[0] + bound[2] / 2, bound[1] + bound[3] / 2)
    out = 5  # Default: Stay still

    if bound[2] * bound[3] > init_area + 5000 or bound[1] < 50:
        out = 2  # Move backward if object is too close
    elif bound[2] * bound[3] < init_area - 5000 or (bound[1] + bound[3]) > 430:
        out = 8  # Move forward if object is far
    elif curr[0] > center[0] + 100:
        out = 6  # Move right if object is to the right
    elif curr[0] < center[0] - 100:
        out = 4  # Move left if object is to the left
    elif curr[1] < center[1] - 50:
        out = 7  # Move forward-left if object is above the center
    elif curr[1] > center[1] + 50:
        out = 9  # Move forward-right if object is below the center

    return out

# Detect and display QR code
def detect_and_display(frame):
    # Use OpenCV QR Code detector
    qr_decoder = cv2.QRCodeDetector()
    data, points, _ = qr_decoder.detectAndDecode(frame)

    if points is not None:
        points = points[0]  # Get coordinates of QR code bounding box
        # Draw bounding box around QR code
        for i in range(4):
            cv2.line(frame, tuple(points[i]), tuple(points[(i+1) % 4]), (0, 255, 0), 2)

        # Calculate the bounding box (x, y, width, height)
        x, y = int(min(points[:, 0])), int(min(points[:, 1]))
        w, h = int(max(points[:, 0])) - x, int(max(points[:, 1])) - y

        # Show QR code details
        cv2.putText(frame, f'QR Code Detected: {data}', (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255))

        # Compute direction based on QR code bounding box
        direction = compute_direction((x, y, w, h))
        send_direction(direction)
    else:
        print('Search...')
        send_direction(5)  # Stay still if no QR code detected

    # Show the frame with QR code detected (if any)
    cv2.imshow('frame', frame)

# Main function
try:
    cap = cv2.VideoCapture(0)  # Change index if needed
    if not cap.isOpened():
        raise IOError("Failed to open camera")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to retrieve frame")
            break

        detect_and_display(frame)

        if cv2.waitKey(1) == 27:  # Press ESC to exit
            break

except Exception as e:
    print("Error:", e)

finally:
    if cap.isOpened():
        cap.release()
    cv2.destroyAllWindows()
    arduino.close()
