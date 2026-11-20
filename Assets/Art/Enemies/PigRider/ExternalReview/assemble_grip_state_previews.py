from pathlib import Path
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parent/'rider_grip_states_v01'
sheet=Image.new('RGB',(3*384,414),(40,40,40));draw=ImageDraw.Draw(sheet)
for i,(frame,label) in enumerate([(0,'DISMOUNT: START / HOLD'),(10,'DISMOUNT: RELEASE / LIFT'),(20,'DISMOUNT: HANDS CLEAR')]):
 image=Image.open(root/'release_frames'/f'{frame:04d}.png').convert('RGB');image.thumbnail((384,384));sheet.paste(image,(i*384,0));draw.text((i*384+8,393),label,fill='white')
sheet.save(root/'dismount_release_steps.png')
