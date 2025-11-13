import mediapipe as mp
import cv2
import ctypes
import math
import time



mp_hands=mp.solutions.hands
mp_draw=mp.solutions.drawing_utils
hand=mp_hands.Hands(max_num_hands=2)



user32=ctypes.windll.user32
screen_w,screen_h=user32.GetSystemMetrics(0),user32.GetSystemMetrics(1)




start_x = 70
start_y = 300
key_width = 50
key_height = 50

keys = [
    ["Q","W","E","R","T","Y","U","I","O","P"],
    ["A","S","D","F","G","H","J","K","L"],
    ["Z","X","C","V","B","N","M"]
]



def move(x,y):
    ctypes.windll.user32.SetCursorPos(int(x),int(y))

def click():
    ctypes.windll.user32.mouse_event(2,0,0,0,0)
    ctypes.windll.user32.mouse_event(4,0,0,0,0)





video = cv2.VideoCapture(0)
video.set(3,640)
video.set(4,480)


prev_x,prev_y=0,0
SMOOTH=5
last_click_time=0
click_delay=0.5
pressed_key=""

while True:
    ret, frame = video.read()
    if not ret:
        break

    
    frame = cv2.flip(frame, 1)
    rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
    results=hand.process(rgb)


    ix,iy=0,0
    pinch=False





    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)



        lm=hand_landmarks.landmark
        ix,iy=int(lm[8].x*640),int(lm[8].y*480)
        tx,ty=int(lm[4].x*640),int(lm[4].y*480)



        sx=(ix/640)*screen_w
        sy=(iy/480)*screen_h



        cx = prev_x + (sx - prev_x)/SMOOTH
        cy = prev_y + (sy - prev_y)/SMOOTH
        move(cx, cy)
        prev_x, prev_y = cx, cy




        if math.hypot(tx-ix,ty-iy)<30:
            pinch=True
            cv2.circle(frame, (ix, iy), 15, (0, 255, 0), cv2.FILLED)



    current_time=time.time()
    for i, row in enumerate(keys):
        for j, key in enumerate(row):
            x = start_x + j * key_width
            y = start_y + i * key_height

      
            cv2.rectangle(frame, (x, y), (x + key_width, y + key_height), (200, 200, 200), 1)
            cv2.putText(frame, key, (x + 10, y + 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)




            if x < ix < x + key_width and y < iy < y + key_height:
          
                cv2.rectangle(frame, (x, y), (x + key_width, y + key_height), (0, 255, 0), -1)
                cv2.putText(frame, key, (x + 10, y + 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

                if pinch and current_time - last_click_time > click_delay:
                    pressed_key = key 
                    print("Pressed:", key)
                    last_click_time = current_time



    if pressed_key != "":
        cv2.putText(frame, f"Pressed: {pressed_key}", (50, 100),
        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)








    cv2.imshow("Live Keyboard", frame)

   
    k = cv2.waitKey(1)
    if k == ord('q'):
        break

video.release()
cv2.destroyAllWindows()














            

