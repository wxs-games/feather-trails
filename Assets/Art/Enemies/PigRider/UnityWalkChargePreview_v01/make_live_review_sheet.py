from pathlib import Path
from PIL import Image,ImageDraw
folder=Path(__file__).resolve().parent/'Evidence'/'LiveReview'
ids=list(range(0,105,8));width,height=135,240
sheet=Image.new('RGB',(7*width,2*(height+22)),(25,25,25));draw=ImageDraw.Draw(sheet)
for i,frame in enumerate(ids):
 image=Image.open(folder/f'frame_{frame:03}.png').convert('RGB');image.thumbnail((width,height));x=(i%7)*width;y=(i//7)*(height+22);sheet.paste(image,(x,y));draw.text((x+3,y+height+4),f'{frame/15:.1f}s',fill='white')
sheet.save(folder/'contact_sheet.png')
