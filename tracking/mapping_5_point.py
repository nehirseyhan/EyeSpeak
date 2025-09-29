import cv2
import mediapipe as mp
import numpy as np

# Initialization
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True)  


cap = cv2.VideoCapture(0)

# Screen dimensions (Hardcoded for now)
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
with open("gaze_points.txt", "w") as file:
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(frame_rgb)

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                h, w, _ = frame.shape

                
                right_iris_indices = [468, 469, 470, 471, 472]
                right_iris_points = np.array([[int(face_landmarks.landmark[i].x * w),
                                            int(face_landmarks.landmark[i].y * h)] for i in right_iris_indices])

                # Calculate the average position for the right iris
                right_iris_center = np.mean(right_iris_points, axis=0).astype(int)
                right_x, right_y = right_iris_center

                
                left_iris_indices = [473, 474, 475, 476, 477]
                left_iris_points = np.array([[int(face_landmarks.landmark[i].x * w),
                                            int(face_landmarks.landmark[i].y * h)] for i in left_iris_indices])

                # Calculate the average position for the left iris
                left_iris_center = np.mean(left_iris_points, axis=0).astype(int)
                left_x, left_y = left_iris_center

                # Draw circles on the calculated iris centers
                cv2.circle(frame, tuple(right_iris_center), 2, (0, 255, 0), -1) 
                cv2.circle(frame, tuple(left_iris_center), 2, (0, 0, 255), -1)   

                # Linear mapping to screen coordinates
                screen_gaze_x = int((right_x / w) * SCREEN_WIDTH)
                screen_gaze_y = int((right_y / h) * SCREEN_HEIGHT)

                
                
                file.write(f"Estimated Gaze Point on Screen: ({screen_gaze_x}, {screen_gaze_y})" + "\n")

    
        cv2.imshow('MediaPipe Iris with Gaze Mapping', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()
