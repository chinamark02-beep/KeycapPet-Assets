"""Trace the two dissimilar marks independently from 05 and 06. The connected component
IDs refer only to these exact thresholded drawings, not other keyboard references."""
from pathlib import Path
import cv2,json
out=Path(__file__).resolve().parent
lines=out.parents[5]/'QK60HE-Linebook'/'lines'
def extract(name,source,rect,threshold,ids,smooth):
 x,y,x1,y1=rect
 a=cv2.imread(str(lines/source),0)[y:y1,x:x1]
 n,labels,stats,_=cv2.connectedComponentsWithStats(cv2.threshold(a,threshold,255,cv2.THRESH_BINARY)[1],connectivity=4)
 p={}
 for i in ids:
  contours,_=cv2.findContours((labels==i).astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
  p[str(i)]=(cv2.approxPolyDP(max(contours,key=cv2.contourArea),smooth,True).reshape(-1,2)+[x,y]).tolist()
 (out/name).write_text(json.dumps(p))
extract('side-marks.json','06-SIDE.jpg',(2700,1050,4450,1420),187,[10,13,16,18,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36],1.65)
extract('left-marks.json','05-left.jpg',(1660,1185,3500,1560),211,[32,41,43,47,48,51,56,60,69,73,76,78,79,80,81,82,83,84,85,86,87],1.55)