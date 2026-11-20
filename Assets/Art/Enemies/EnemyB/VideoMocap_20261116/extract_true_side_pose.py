import os,json,cv2,mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
video=os.path.join(os.environ['USERPROFILE'],'Downloads','河南牧业经济学院惠济校区邮编查询 (2).mp4')
model=os.path.join(os.environ['TEMP'],'codex_pose_landmarker_lite.task')
out=os.path.join(os.getcwd(),'Assets','Art','Enemies','EnemyB','VideoMocap_20261116','pose_true_side_landmarks.json')
cap=cv2.VideoCapture(video);fps=cap.get(cv2.CAP_PROP_FPS);frames=[]; n=0
options=vision.PoseLandmarkerOptions(base_options=python.BaseOptions(model_asset_path=model),running_mode=vision.RunningMode.VIDEO,num_poses=1,min_pose_detection_confidence=.3,min_pose_presence_confidence=.3,min_tracking_confidence=.3)
with vision.PoseLandmarker.create_from_options(options) as detector:
 while True:
  ok,image=cap.read()
  if not ok: break
  result=detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(image,cv2.COLOR_BGR2RGB)),round(n*1000/fps))
  def points(seq):return [[round(p.x,6),round(p.y,6),round(p.z,6),round(p.visibility,5)] for p in seq]
  frames.append({'frame':n,'time':round(n/fps,6),'image':points(result.pose_landmarks[0]) if result.pose_landmarks else None,'world':points(result.pose_world_landmarks[0]) if result.pose_world_landmarks else None});n+=1
with open(out,'w',encoding='utf8') as f:json.dump({'source':os.path.basename(video),'fps':fps,'method':'MediaPipe Pose Landmarker Lite; coordinates are estimated, not calibrated 3D motion capture','frames':frames},f,ensure_ascii=False)
print('frames',len(frames),'detected',sum(x['image'] is not None for x in frames),'output',out)

