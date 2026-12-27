import cv2,numpy as np,mediapipe as mp,sys
from mediapipe.tasks.python import vision,BaseOptions as B
a,b=map(int,sys.argv[1:3]); c=cv2.VideoCapture("/root/.claude/uploads/da789c26-4bf5-5ba5-a6a8-e186e7125e4d/e87cd0d9-6767901878783929130.mp4"); c.set(1,a)
d=vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(base_options=B(model_asset_path=".montazh/pose.task"),running_mode=vision.RunningMode.VIDEO,min_pose_detection_confidence=.3,min_tracking_confidence=.3))
O=[]
for i in range(a,b):
    ok,f=c.read(); g=np.clip(255*(f/255.)**.6,0,255).astype(np.uint8)   # тёмный костюм подсвечиваем
    r=d.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=g[...,::-1].copy()),int(i*1000/30))
    O.append([[p.x*720,p.y*1280,p.z*720,p.visibility] for p in r.pose_landmarks[0]] if r.pose_landmarks else [[np.nan]*4]*33)
np.save(f".montazh/p{a}.npy",np.array(O))
