from pathlib import Path
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parent/'grip_topdown_v01'
def sheet(paths,cols,name):
 cell=256;rows=(len(paths)+cols-1)//cols;result=Image.new('RGB',(cols*cell,rows*(cell+22)),(40,40,40));draw=ImageDraw.Draw(result)
 for i,path in enumerate(paths):
  x=(i%cols)*cell;y=(i//cols)*(cell+22);im=Image.open(path).convert('RGB');im.thumbnail((cell,cell));result.paste(im,(x,y));draw.text((x+5,y+cell+4),path.stem,fill='white')
 result.save(root/name)
sheet(sorted((root/'angles').glob('*.png')),4,'angles_contact_sheet.png')
sheet(sorted((root/'frames').glob('*.png')),8,'motion_contact_sheet.png')
