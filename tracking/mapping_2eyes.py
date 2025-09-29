import cv2
import mediapipe as mp
import numpy as np


SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1200

def get_iris_center(landmarks, indices, frame_width, frame_height):

    points = []
    z_values = []
    for i in indices:
        lm = landmarks.landmark[i]
        x = int(lm.x * frame_width)
        y = int(lm.y * frame_height)
        points.append([x, y])
        z_values.append(lm.z)
    center = np.mean(points, axis=0).astype(int)
    avg_z = np.mean(z_values)
    return center[0], center[1], avg_z

def map_to_screen(x, y, z, frame_width, frame_height, screen_width, screen_height):

    x = x / frame_width 
    y = y / frame_height

    screen_x = int(x * screen_width)
    screen_y = int(y * screen_height)
   
    screen_x -= int((0.5 - x) * z * SCREEN_WIDTH/2 * screen_width)
    screen_y -= int((0.5 - y) * z * SCREEN_HEIGHT/2 * screen_height)
    
    return screen_x, screen_y

def calculate_gaze_point(face_landmarks, frame_width, frame_height, screen_width, screen_height):

    right_indices = [468, 469, 470, 471, 472]
    left_indices = [473, 474, 475, 476, 477]
    
    right_x, right_y, right_z = get_iris_center(face_landmarks, right_indices, frame_width, frame_height)
    left_x, left_y, left_z = get_iris_center(face_landmarks, left_indices, frame_width, frame_height)
    
    avg_x = int((right_x + left_x) / 2)
    avg_y = int((right_y + left_y) / 2)
    avg_z = (right_z + left_z) / 2
    
    return map_to_screen(avg_x, avg_y, avg_z, frame_width, frame_height, screen_width, screen_height)

def main():
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True)
    cap = cv2.VideoCapture(0)
    
    with open("gaze_points.txt", "w") as file:
        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                break
            
            frame_height, frame_width, _ = frame.shape
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(frame_rgb)
            
            if results.multi_face_landmarks:
                for face_landmarks in results.multi_face_landmarks:
                    screen_x, screen_y = calculate_gaze_point(face_landmarks, frame_width, frame_height, SCREEN_WIDTH, SCREEN_HEIGHT)
                    
                    if screen_x < 0:
                        screen_x = 0
                    elif screen_x > SCREEN_WIDTH:
                        screen_x = SCREEN_WIDTH 
                
                    if screen_y < 0:
                        screen_y = 0
                    elif screen_y > SCREEN_HEIGHT:
                        screen_y = SCREEN_HEIGHT
                    file.write(f"Estimated Gaze Point on Screen: ({screen_x}, {screen_y})\n")
                    
                  
                    cv2.circle(frame, (screen_x, screen_y), 5, (255, 0, 0), -1)
            
            cv2.imshow('Gaze Tracking', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()