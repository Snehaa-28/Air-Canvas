import cv2
import numpy as np
import mediapipe as mp
from collections import deque
import tkinter as tk
from tkinter import Button, filedialog


def save_image():
    import tkinter.messagebox as msgbox
    file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"), ("All Files", "*.*")])
    if file_path:
        cv2.imwrite(file_path, paintWindow)
    if file_path:
        cv2.imwrite(file_path, paintWindow)
        msgbox.showinfo("Success", "File saved successfully!")
def start_drawing():
    root.destroy()
    run_paint()

def run_paint():
    # Arrays to handle points of different colors
    bpoints = [deque(maxlen=1024)]
    gpoints = [deque(maxlen=1024)]
    rpoints = [deque(maxlen=1024)]
    ypoints = [deque(maxlen=1024)]

    # Indexes to manage the points for each color
    blue_index = 0
    green_index = 0
    red_index = 0
    yellow_index = 0

    # Kernel for dilation (not used in this code but can be useful for noise removal in the future)
    kernel = np.ones((5,5), np.uint8)

    colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (0, 255, 255)]
    colorIndex = 0  # Default color: Blue

    # Canvas setup
    global paintWindow 
    paintWindow = np.zeros((471, 636, 3)) + 255


    

    # Create a window for the paint
    cv2.namedWindow('Paint', cv2.WINDOW_AUTOSIZE)

    # Initialize MediaPipe Hands
    mpHands = mp.solutions.hands
    hands = mpHands.Hands(max_num_hands=1, min_detection_confidence=0.6)
    mpDraw = mp.solutions.drawing_utils

    # Initialize webcam
    cap = cv2.VideoCapture(0)
    ret = True


    # Function to fill the polygon when it is closed

    def fill_polygon(points, color):
        if len(points) > 2 and points[0] is not None and points[-1] is not None:
            if abs(points[0][0] - points[-1][0]) < 10 and abs(points[0][1] - points[-1][1]) < 10:
                points_array = np.array([points], dtype=np.int32)
                cv2.fillPoly(paintWindow, points_array, color)
                cv2.fillPoly(frame, points_array, color)
                return True  # Return True when polygon is filled
        return False

    while ret:
        ret, frame = cap.read()
        x, y, c = frame.shape

        # Flip the frame horizontally for a mirror effect
        frame = cv2.flip(frame, 1)
        framergb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Draw the buttons on the frame
        frame = cv2.rectangle(frame, (10, 1), (90, 65), (0, 0, 0), 2)
        frame = cv2.rectangle(frame, (100, 1), (180, 65), (255, 0, 0), 2)
        frame = cv2.rectangle(frame, (190, 1), (270, 65), (0, 255, 0), 2)
        frame = cv2.rectangle(frame, (280, 1), (360, 65), (0, 0, 255), 2)
        frame = cv2.rectangle(frame, (370, 1), (450, 65), (0, 255, 255), 2)
        frame = cv2.rectangle(frame, (460, 1), (540, 65), (0, 0, 0), 2)  # save button
        cv2.putText(frame, "CLEAR", (30, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2, cv2.LINE_AA)
        cv2.putText(frame, "BLUE", (120, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2, cv2.LINE_AA)
        cv2.putText(frame, "GREEN", (210, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2, cv2.LINE_AA)
        cv2.putText(frame, "RED", (300, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2, cv2.LINE_AA)
        cv2.putText(frame, "YELLOW", (380, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2, cv2.LINE_AA)
        cv2.putText(frame, "SAVE", (480, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2, cv2.LINE_AA)

        # Get hand landmarks
        result = hands.process(framergb)

        if result.multi_hand_landmarks:
            landmarks = []
            for handslms in result.multi_hand_landmarks:
                for lm in handslms.landmark:
                    lmx = int(lm.x * 640)
                    lmy = int(lm.y * 480)
                    landmarks.append([lmx, lmy])

                mpDraw.draw_landmarks(frame, handslms, mpHands.HAND_CONNECTIONS)

            fore_finger = (landmarks[8][0], landmarks[8][1])
            center = fore_finger
            thumb = (landmarks[4][0], landmarks[4][1])
            cv2.circle(frame, center, 3, (0, 255, 0), -1)

            # Check if thumb and index are near each other for color/clear functionality
            if thumb[1] - center[1] < 30:
                bpoints.append(deque(maxlen=512))
                blue_index += 1
                gpoints.append(deque(maxlen=512))
                green_index += 1
                rpoints.append(deque(maxlen=512))
                red_index += 1
                ypoints.append(deque(maxlen=512))
                yellow_index += 1

            elif center[1] <= 65:  # Handle color, save and clear box
                if 40 <= center[0] <= 90:
                    bpoints = [deque(maxlen=512)]
                    gpoints = [deque(maxlen=512)]
                    rpoints = [deque(maxlen=512)]
                    ypoints = [deque(maxlen=512)]
                    blue_index = 0
                    green_index = 0
                    red_index = 0
                    yellow_index = 0
                    paintWindow[67:, :, :] = 255  # Clear the canvas
                elif 100 <= center[0] <= 180:
                    colorIndex = 0  # Blue
                elif 190 <= center[0] <= 270:
                    colorIndex = 1  # Green
                elif 280 <= center[0] <= 360:
                    colorIndex = 2  # Red
                elif 370 <= center[0] <= 450:
                    colorIndex = 3  # Yellow
                elif 450 <= center[0] <= 530: 
                        save_image()

            else:
                if colorIndex == 0:
                    bpoints[blue_index].appendleft(center)
                elif colorIndex == 1:
                    gpoints[green_index].appendleft(center)
                elif colorIndex == 2:
                    rpoints[red_index].appendleft(center)
                elif colorIndex == 3:
                    ypoints[yellow_index].appendleft(center)

        else:
            bpoints.append(deque(maxlen=512))
            blue_index += 1
            gpoints.append(deque(maxlen=512))
            green_index += 1
            rpoints.append(deque(maxlen=512))
            red_index += 1
            ypoints.append(deque(maxlen=512))
            yellow_index += 1

        # Draw the lines and fill polygons when closed shapes are detected
        points = [bpoints, gpoints, rpoints, ypoints]
        for i in range(len(points)):
            for j in range(len(points[i])):
                if fill_polygon(points[i][j], colors[i]):
                    points[i][j] = deque(maxlen=512)  # Reset deque after filling polygon
                for k in range(1, len(points[i][j])):
                    if points[i][j][k - 1] is None or points[i][j][k] is None:
                        continue
                    cv2.line(frame, points[i][j][k - 1], points[i][j][k], colors[i], 3)
                    cv2.line(paintWindow, points[i][j][k - 1], points[i][j][k], colors[i], 3)

        cv2.imshow("Output", frame)
        cv2.imshow("Paint", paintWindow)
         
        if cv2.waitKey(1) == ord('q'):
            break

    # Release the webcam and close all windows
    cap.release()
    cv2.destroyAllWindows()


# Home screen setup
root = tk.Tk()
root.title("Virtual Drawing")
root.geometry("300x200")
btn_start = Button(root, text="Start Drawing", command=start_drawing, font=("Arial", 14))
btn_start.pack(pady=50)
root.mainloop()