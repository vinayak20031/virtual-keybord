import cv2
import mediapipe as mp
import ctypes
import math
import time



last_click_time = 0  
CLICK_DELAY = 0.5 
pinch_active = False


VOLUME_DELAY = 0.3  # seconds
last_vol_time = 0


SCREENSHOT_DELAY = 2
last_screenshot_time = 0

mp_hands=mp.solutions.hands
mp_draw=mp.solutions.drawing_utils
hands=mp_hands.Hands(max_num_hands=2)

user32 = ctypes.windll.user32
SCREEN_W, SCREEN_H = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)

video=cv2.VideoCapture(0)
video.set(3,640)
video.set(4,480)



prev_x, prev_y = 0, 0
SMOOTH = 5




VK_volume_UP=0xAF
VK_volume_DOWN=0xAE

prev_dis=0



def move(x, y):
    ctypes.windll.user32.SetCursorPos(int(x), int(y))

def left_click():
    ctypes.windll.user32.mouse_event(2, 0, 0, 0, 0)  
    ctypes.windll.user32.mouse_event(4, 0, 0, 0, 0)  


def volume_up():
    ctypes.windll.user32.keybd_event(VK_volume_UP,0,0,0)#press the up button
    ctypes.windll.user32.keybd_event(VK_volume_UP,0,2,0)#realse the button

def volume_down():
    ctypes.windll.user32.keybd_event(VK_volume_DOWN,0,0,0)#press the up button
    ctypes.windll.user32.keybd_event(VK_volume_DOWN,0,2,0)#realse the button

def take_screenshot(frame):
    filename = f"screenshot_{int(time.time())}.png"
    cv2.imwrite(filename, frame)
    print(f"✅ Screenshot saved: {filename}")

while True:
    ret,frame=video.read()
    if not ret:
        break

    frame=cv2.flip(frame,1)
    rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
    results=hands.process(rgb)



    if results.multi_hand_landmarks:
        for lm in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame,lm,mp_hands.HAND_CONNECTIONS)



            thumb = lm.landmark[4]
            index = lm.landmark[8]
            middle = lm.landmark[12]
            ring = lm.landmark[16]
            pinky = lm.landmark[20]




            index=lm.landmark[8]
            thumb=lm.landmark[4]
            index_x=int(lm.landmark[8].x*640)
            index_y=int(lm.landmark[8].y*480)
            
            # print(web_x)
            # print(web_y)


            sx=(index_x/640)*SCREEN_W
            sy=(index_y/480)*SCREEN_H
            # print(sx)
            # print(sy)




            cx = prev_x + (sx - prev_x)/SMOOTH
            cy = prev_y + (sy - prev_y)/SMOOTH
            move(cx, cy)
            prev_x, prev_y = cx, cy




            distance=math.sqrt((index.x-thumb.x)**2 + (index.y-thumb.y)**2)

            current_time = time.time()

            if distance < 0.03 and current_time - last_click_time > CLICK_DELAY:
                if not pinch_active: 
                    left_click()
                    last_click_time = current_time
                    pinch_active=True
                    text = "Pinch Detected"
                    color = (0, 0, 255)
            else:
                text = "No Click"
                pinch_active=False
                color = (0, 255, 0)




            if current_time - last_vol_time > VOLUME_DELAY:
                if distance-prev_dis>0.05:
                    volume_up()
                    last_vol_time = current_time
                elif prev_dis-distance>0.05:
                    volume_down()
                    last_vol_time = current_time


            prev_dis=distance


            index_up = index.y < lm.landmark[6].y
            middle_up = middle.y < lm.landmark[10].y
            ring_up = ring.y < lm.landmark[14].y
            pinky_up = pinky.y < lm.landmark[18].y

            if index_up and middle_up and not ring_up and not pinky_up:
                if current_time - last_screenshot_time > SCREENSHOT_DELAY:
                    take_screenshot(frame)
                    last_screenshot_time = current_time
                    gesture_text = "Screenshot Taken"
            else:
                gesture_text = ""






            cv2.putText(frame, f"Dist: {distance:.2f}", (10,150), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
            cv2.putText(frame, f"{gesture_text}", (30, 110), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 3)
            cv2.putText(frame, text, (30, 70), cv2.FONT_HERSHEY_SIMPLEX, 1.1, color, 3)








    cv2.imshow("live frame",frame)
    k=cv2.waitKey(1)
    if k==ord('q'):
        break


video.release()
cv2.destroyAllWindows()
