import cv2
import pandas as pd
from ultralytics import YOLO
import cvzone
import time
from tracker import*
import firebase_admin
from firebase_admin import db, credentials
# load Tarined Model
model=YOLO('yolov8s.pt')

# #connect with firebase database
# cred = credentials.Certificate("serviceAccountKey.json")
# firebase_admin.initialize_app(cred,{
#     'databaseURl':'https://vehicels-tracking-count-default-rtdb.firebaseio.com/'
# })

#tracker event
def Traffic_Track(event, x, y, flags, param):
    if event == cv2.EVENT_MOUSEMOVE :  
        point = [x, y]
        # print(point)
  
        
#video and live camera load
cap=cv2.VideoCapture('tf.mp4')
#cap=cv2.VideoCapture(0)

#dataset load
my_file = open("coco.txt", "r")
data = my_file.read()
class_list = data.split("\n") 
#print(class_list)

# requires variables
trackerc=Tracker()
trackerb=Tracker()
trackert=Tracker()
trackerm=Tracker()
cy1=184
cy2=209
offset=8
count=0
encar={}
levcar={}
countercaren=[]
countercarlev=[]

downbus={}
counterbusdown=[]
upbus={}
counterbusup=[]

entruck={}
countertrucken=[]
levtruck={}
countertrucklev=[]

enmotorcycle={}
countermotorcycleen=[]
levmotorcycle={}
countermotorcyclelev=[]

# Author display name (update this to your preferred name)
AUTHOR_NAME = "Oishi"

# Speed estimation settings (approximate distance in meters between cy1 and cy2)
# Tune ZONE_DISTANCE_METERS to match the real-world distance in your camera view.
FPS = cap.get(cv2.CAP_PROP_FPS)
if not FPS or FPS <= 0:
    FPS = 30.0
ZONE_DISTANCE_METERS = 4.5
SPEED_LIMIT_KMH = 80.0
OVERSPEED_COLOR = (0, 0, 255)  # Pure Red (BGR) for overspeeding vehicles only

speed_data = {
    "car": {},
    "bus": {},
    "truck": {},
    "motorcycle": {},
}
overspeed_vehicles = set()

def estimate_speed_kmh(start_frame, end_frame, fps, distance_m):
    """Estimate speed in km/h from frame count difference between two lines."""
    elapsed_sec = (end_frame - start_frame) / fps
    if elapsed_sec <= 0:
        return None
    return (distance_m / elapsed_sec) * 3.6

# Per-class BGR border colors (none use pure red; red is reserved for overspeeding)
CLASS_COLORS = {
    "car": (255, 200, 0),         # Cyan-Blue
    "bus": (0, 165, 255),         # Orange
    "truck": (220, 80, 220),      # Purple
    "motorcycle": (120, 255, 60), # Bright Green
}

def draw_vehicle_box(frame, x1, y1, x2, y2, obj_id, label, color, speed_kmh=None):
    """Draw border-only rectangle; turn pure red ONLY when overspeeding."""
    is_overspeed = speed_kmh is not None and speed_kmh > SPEED_LIMIT_KMH
    box_color = OVERSPEED_COLOR if is_overspeed else color
    thickness = 3 if is_overspeed else 2
    cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, thickness)
    text = f"{label} #{obj_id}"
    if speed_kmh is not None:
        text += f" {int(round(speed_kmh))} km/h"
    if is_overspeed:
        text += " !"
    ty = y1 - 6 if y1 > 20 else y2 + 15
    # Crisp 1px drop shadow for readability without a filled box
    cv2.putText(frame, text, (x1 + 1, ty + 1), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 2, cv2.LINE_AA)
    cv2.putText(frame, text, (x1, ty), cv2.FONT_HERSHEY_SIMPLEX, 0.45, box_color, 1, cv2.LINE_AA)

def draw_speed_limit_badge(frame, limit_kmh, overspeed_count):
    """Draw a compact top-center HUD pill showing speed limit and overspeed count."""
    h_frame, w_frame = frame.shape[:2]
    text = f"LIMIT: {int(limit_kmh)} km/h  |  OVERSPEED: {overspeed_count}"
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.52
    thickness = 1
    (tw, th), _ = cv2.getTextSize(text, font, scale, thickness)
    pad_x, pad_y = 16, 10
    x1 = (w_frame - tw) // 2 - pad_x
    x2 = (w_frame + tw) // 2 + pad_x
    y1 = 12
    y2 = y1 + th + pad_y * 2
    overlay = frame.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), (22, 26, 34), -1)
    cv2.addWeighted(overlay, 0.72, frame, 0.28, 0, frame)
    border_col = OVERSPEED_COLOR if overspeed_count > 0 else (70, 78, 92)
    cv2.rectangle(frame, (x1, y1), (x2, y2), border_col, 1)
    cv2.rectangle(frame, (x1, y1), (x2, y1 + 3), border_col, -1)
    cv2.putText(frame, text, (x1 + pad_x, y2 - pad_y), font, scale, (240, 244, 248), thickness, cv2.LINE_AA)

def draw_hud_panel(frame, x, y, w, h, title, accent_color, items):
    """Draw a sleek semi-transparent dark HUD card with class-colored dots."""
    overlay = frame.copy()
    cv2.rectangle(overlay, (x, y), (x + w, y + h), (22, 26, 34), -1)
    cv2.addWeighted(overlay, 0.72, frame, 0.28, 0, frame)
    # Subtle border and top accent bar
    cv2.rectangle(frame, (x, y), (x + w, y + h), (70, 78, 92), 1)
    cv2.rectangle(frame, (x, y), (x + w, y + 3), accent_color, -1)
    # Title
    cv2.putText(frame, title, (x + 12, y + 24), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (240, 244, 248), 1, cv2.LINE_AA)
    # 2x2 grid of counts
    positions = [
        (x + 12, y + 52), (x + 148, y + 52),
        (x + 12, y + 80), (x + 148, y + 80),
    ]
    for (px, py), (label, value, dot_color) in zip(positions, items):
        cv2.circle(frame, (px + 4, py - 4), 4, dot_color, -1)
        cv2.putText(frame, f"{label}: {value}", (px + 14, py), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (235, 240, 245), 1, cv2.LINE_AA)

def draw_author_badge(frame, text):
    """Draw a clean semi-transparent badge at the bottom-right corner."""
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.52
    thickness = 1
    (tw, th), _ = cv2.getTextSize(text, font, scale, thickness)
    h_frame, w_frame = frame.shape[:2]
    pad_x, pad_y = 14, 8
    margin = 14
    x2 = w_frame - margin
    x1 = x2 - tw - pad_x * 2
    y2 = h_frame - margin
    y1 = y2 - th - pad_y * 2
    overlay = frame.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), (22, 26, 34), -1)
    cv2.addWeighted(overlay, 0.72, frame, 0.28, 0, frame)
    cv2.rectangle(frame, (x1, y1), (x2, y2), (70, 78, 92), 1)
    cv2.putText(frame, text, (x1 + pad_x, y2 - pad_y), font, scale, (240, 244, 248), thickness, cv2.LINE_AA)

# Initialize timer
last_update_time = time.time()

while True:    
    ret,frame = cap.read()
    if not ret:
        break
    count += 1
    if count % 3 != 0:
        continue
    frame=cv2.resize(frame,(1020,500))
    results=model.predict(frame)
 #   print(results)
    a=results[0].boxes.data
    px=pd.DataFrame(a).astype("float")
#    print(px)
    listc=[] #car class
    listb=[] #bus class
    listt=[] #truck class
    listm=[] #motorcycle class
    for index,row in px.iterrows():
#        print(row)
        x1=int(row[0])
        y1=int(row[1])
        x2=int(row[2])
        y2=int(row[3])
        d=int(row[5])
        c=class_list[d]
        if 'car' in c:
           listc.append([x1,y1,x2,y2])
          
        elif'bus' in c:
            listb.append([x1,y1,x2,y2])
          
        elif 'truck' in c:
             listt.append([x1,y1,x2,y2])

        elif 'motorcycle' in c:
            listm.append([x1, y1, x2, y2])
            
    #for car
    bbox_idxc=trackerc.update(listc)
    #for bus
    bbox_idxb = trackerb.update(listb)
    #for truck
    bbox_idxt = trackert.update(listt)
    #For motorcycle
    bbox_idxm = trackerm.update(listm)


##################################FOR CAR COUNTING################################################
    for bboxc in bbox_idxc:
        x3,y3,x4,y4,idc=bboxc
        cx3=int(x3+x4)//2
        cy3=int(y3+y4)//2
        # -----------------------------car up------------------------------
        if cy1<(cy3+offset) and cy1>(cy3-offset) and idc not in encar:
            encar[idc]=count
        if idc in encar:
            if cy2 < (cy3 + offset) and cy2 > (cy3 - offset):
                cv2.circle(frame,(cx3,cy3),4,CLASS_COLORS["car"],-1)
                if countercaren.count(idc)==0:
                    countercaren.append(idc)
                    spd = estimate_speed_kmh(encar[idc], count, FPS, ZONE_DISTANCE_METERS)
                    if spd is not None:
                        speed_data["car"][idc] = spd
                        if spd > SPEED_LIMIT_KMH:
                            overspeed_vehicles.add(("car", idc))
#-----------------------------car Down------------------------------
        if cy2<(cy3+offset) and cy2>(cy3-offset) and idc not in levcar:
            levcar[idc]=count
        if idc in levcar:
            if cy1 < (cy3 + offset) and cy1 > (cy3 - offset):
                cv2.circle(frame,(cx3,cy3),4,CLASS_COLORS["car"],-1)
                if countercarlev.count(idc)==0:
                    countercarlev.append(idc)
                    spd = estimate_speed_kmh(levcar[idc], count, FPS, ZONE_DISTANCE_METERS)
                    if spd is not None:
                        speed_data["car"][idc] = spd
                        if spd > SPEED_LIMIT_KMH:
                            overspeed_vehicles.add(("car", idc))
        draw_vehicle_box(frame, x3, y3, x4, y4, idc, "CAR", CLASS_COLORS["car"], speed_data["car"].get(idc))

##################################FOR BUS COUNTING ################################################
    for bboxb in bbox_idxb:
        x5,y5,x6,y6,idb=bboxb
        cx4=int(x5+x6)//2
        cy4=int(y5+y6)//2
        # -----------------------------BUS up------------------------------
        if cy1 < (cy4 + offset) and cy1 > (cy4 - offset) and idb not in upbus:
            upbus[idb] = count
        if idb in upbus:
            if cy2 < (cy4 + offset) and cy2 > (cy4 - offset):
                cv2.circle(frame, (cx4, cy4), 4, CLASS_COLORS["bus"], -1)
                if counterbusup.count(idb) == 0:
                    counterbusup.append(idb)
                    spd = estimate_speed_kmh(upbus[idb], count, FPS, ZONE_DISTANCE_METERS)
                    if spd is not None:
                        speed_data["bus"][idb] = spd
                        if spd > SPEED_LIMIT_KMH:
                            overspeed_vehicles.add(("bus", idb))
 # -----------------------------BUS Down------------------------------
        if cy2 < (cy4 + offset) and cy2 > (cy4 - offset) and idb not in downbus:
            downbus[idb] = count
        if idb in downbus:
            if cy1 < (cy4 + offset) and cy1 > (cy4 - offset):
                cv2.circle(frame, (cx4, cy4), 4, CLASS_COLORS["bus"], -1)
                if counterbusdown.count(idb) == 0:
                    counterbusdown.append(idb)
                    spd = estimate_speed_kmh(downbus[idb], count, FPS, ZONE_DISTANCE_METERS)
                    if spd is not None:
                        speed_data["bus"][idb] = spd
                        if spd > SPEED_LIMIT_KMH:
                            overspeed_vehicles.add(("bus", idb))
        draw_vehicle_box(frame, x5, y5, x6, y6, idb, "BUS", CLASS_COLORS["bus"], speed_data["bus"].get(idb))

####################################### FOR TRUCK COUNTING  ######################################################
    for bboxt in bbox_idxt:
        x7,y7,x8,y8,idt=bboxt
        cx5=int(x7+x8)//2
        cy5=int(y7+y8)//2

        # -----------------------------TRUCK ENTERING------------------------------
        if cy1<(cy5+offset) and cy1>(cy5-offset) and idt not in entruck:
            entruck[idt]=count
        if idt in entruck:
            if cy2 < (cy5 + offset) and cy2 > (cy5 - offset):
                cv2.circle(frame,(cx5,cy5),4,CLASS_COLORS["truck"],-1)
                if countertrucken.count(idt)==0:
                    countertrucken.append(idt)
                    spd = estimate_speed_kmh(entruck[idt], count, FPS, ZONE_DISTANCE_METERS)
                    if spd is not None:
                        speed_data["truck"][idt] = spd
                        if spd > SPEED_LIMIT_KMH:
                            overspeed_vehicles.add(("truck", idt))
 # -----------------------------TRUCK LEAVING ------------------------------
        if cy2 < (cy5 + offset) and cy2 > (cy5 - offset) and idt not in levtruck:
            levtruck[idt] = count
        if idt in levtruck:
            if cy1 < (cy5 + offset) and cy1 > (cy5 - offset):
                cv2.circle(frame, (cx5, cy5), 4, CLASS_COLORS["truck"], -1)
                if countertrucklev.count(idt) == 0:
                    countertrucklev.append(idt)
                    spd = estimate_speed_kmh(levtruck[idt], count, FPS, ZONE_DISTANCE_METERS)
                    if spd is not None:
                        speed_data["truck"][idt] = spd
                        if spd > SPEED_LIMIT_KMH:
                            overspeed_vehicles.add(("truck", idt))
        draw_vehicle_box(frame, x7, y7, x8, y8, idt, "TRUCK", CLASS_COLORS["truck"], speed_data["truck"].get(idt))

####################################### FOR MOTORCYCLE COUNTING  ######################################################
    for bboxm in bbox_idxm:
        x9, y9, x10, y10, idm = bboxm
        cx6 = int(x9 + x10) // 2
        cy6 = int(y9 + y10) // 2

        # -----------------------------MOTORCYCLE ENTERING------------------------------
        if cy1 < (cy6 + offset) and cy1 > (cy6 - offset) and idm not in enmotorcycle:
            enmotorcycle[idm] = count
        if idm in enmotorcycle:
            if cy2 < (cy6 + offset) and cy2 > (cy6 - offset):
                cv2.circle(frame, (cx6, cy6), 4, CLASS_COLORS["motorcycle"], -1)
                if countermotorcycleen.count(idm) == 0:
                    countermotorcycleen.append(idm)
                    spd = estimate_speed_kmh(enmotorcycle[idm], count, FPS, ZONE_DISTANCE_METERS)
                    if spd is not None:
                        speed_data["motorcycle"][idm] = spd
                        if spd > SPEED_LIMIT_KMH:
                            overspeed_vehicles.add(("motorcycle", idm))
        # -----------------------------MOTORCYCLE LEAVING ------------------------------
        if cy2 < (cy6 + offset) and cy2 > (cy6 - offset) and idm not in levmotorcycle:
            levmotorcycle[idm] = count
        if idm in levmotorcycle:
            if cy1 < (cy6 + offset) and cy1 > (cy6 - offset):
                cv2.circle(frame, (cx6, cy6), 4, CLASS_COLORS["motorcycle"], -1)
                if countermotorcyclelev.count(idm) == 0:
                    countermotorcyclelev.append(idm)
                    spd = estimate_speed_kmh(levmotorcycle[idm], count, FPS, ZONE_DISTANCE_METERS)
                    if spd is not None:
                        speed_data["motorcycle"][idm] = spd
                        if spd > SPEED_LIMIT_KMH:
                            overspeed_vehicles.add(("motorcycle", idm))
        draw_vehicle_box(frame, x9, y9, x10, y10, idm, "BIKE", CLASS_COLORS["motorcycle"], speed_data["motorcycle"].get(idm))

    cv2.line(frame, (1, cy1), (1018, cy1), (80, 220, 80), 2)
    cv2.line(frame, (1, cy2), (1018, cy2), (80, 80, 240), 2)
    cv2.putText(frame, "IN", (10, cy1 - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (80, 220, 80), 1, cv2.LINE_AA)
    cv2.putText(frame, "OUT", (10, cy2 + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (80, 80, 240), 1, cv2.LINE_AA)
    #COUNTING THROUGH A VARIABLE
    caren=len(countercaren)
    carlev=len(countercarlev)
    busen=len(counterbusup)
    buslev=len(counterbusdown)
    trucken=len(countertrucken)
    trucklev=len(countertrucklev)
    motorcycleen=len(countermotorcycleen)
    motorcyclelev=len(countermotorcyclelev)
#=============================== UPDATE DATA TO FIREBASE DATABSE ==============================
    # # Update database every 10 seconds
    # current_time = time.time()
    # if current_time - last_update_time >= 10:
    #     last_update_time = current_time
    #
    #     # # For CAR
    #     refc = db.reference(f'VEHICELS_STATUS/CAR')
    #     refc.child('Entering_CAR').set(caren)
    #     refc.child('Leaving_CAR').set(carlev)
    #
    #     # For BUS
    #     refb = db.reference(f'VEHICELS_STATUS/BUS')
    #     refb.child('Entering_BUS').set(busen)
    #     refb.child('Leaving_BUS').set(buslev)
    #
    #     # #For TRUCK
    #     reft = db.reference(f'VEHICELS_STATUS/TRUCK')
    #     reft.child('Entering_TRUCK').set(trucken)
    #     reft.child('Leaving_TRUCK').set(trucklev)
    #
    #     # FOR MOTORCYCLE
    #     refm = db.reference(f'VEHICELS_STATUS/MOTORCYCLE')
    #     refm.child('Entering_MOTORCYCLE').set(motorcycleen)
    #     refm.child('Leaving_MOTORCYCLE').set(motorcyclelev)

########################### SHOWING INFORMATION ON THE SCREEN ############################
    draw_hud_panel(
        frame, 14, 12, 280, 96,
        "ENTERING", (80, 220, 80),
        [
            ("CAR", caren, CLASS_COLORS["car"]),
            ("BUS", busen, CLASS_COLORS["bus"]),
            ("TRUCK", trucken, CLASS_COLORS["truck"]),
            ("BIKE", motorcycleen, CLASS_COLORS["motorcycle"]),
        ],
    )
    draw_hud_panel(
        frame, 726, 12, 280, 96,
        "LEAVING", (80, 80, 240),
        [
            ("CAR", carlev, CLASS_COLORS["car"]),
            ("BUS", buslev, CLASS_COLORS["bus"]),
            ("TRUCK", trucklev, CLASS_COLORS["truck"]),
            ("BIKE", motorcyclelev, CLASS_COLORS["motorcycle"]),
        ],
    )
    draw_speed_limit_badge(frame, SPEED_LIMIT_KMH, len(overspeed_vehicles))
    draw_author_badge(frame, f"Authorized by: {AUTHOR_NAME}")

    cv2.imshow("Traffic_Track", frame)
    if cv2.waitKey(1) & 0xFF in (27, ord('q')):
        break
cap.release()
cv2.destroyAllWindows()
