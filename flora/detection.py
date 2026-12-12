"""Prévia facial local: posições por quadro, sem reconhecimento de identidade."""
import argparse
from pathlib import Path
import cv2


def iou(a,b):
    x,y,w,h=a; X,Y,W,H=b
    inter=max(0,min(x+w,X+W)-max(x,X))*max(0,min(y+h,Y+H)-max(y,Y))
    return inter/max(1,w*h+W*H-inter)


class FaceDetector:
    def __init__(self, model=None):
        self.model=None
        if model:
            self.model=cv2.FaceDetectorYN.create(str(model),'',(320,320),0.8,0.3,5000)
        else:
            self.frontal=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
            self.profile=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_profileface.xml')
            if self.frontal.empty() or self.profile.empty():
                raise RuntimeError('Classificadores OpenCV ausentes.')

    def detect(self, frame):
        h,w=frame.shape[:2]
        if self.model is not None:
            self.model.setInputSize((w,h))
            _,faces=self.model.detect(frame)
            if faces is None: return []
            boxes=[tuple(map(int,f[:4])) for f in faces]
        else:
            gray=cv2.equalizeHist(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY))
            args=dict(scaleFactor=1.1,minNeighbors=5,minSize=(30,30))
            boxes=[tuple(map(int,b)) for b in self.frontal.detectMultiScale(gray,**args)]
            boxes += [tuple(map(int,b)) for b in self.profile.detectMultiScale(gray,**args)]
            boxes += [(w-int(x)-int(bw),int(y),int(bw),int(bh)) for x,y,bw,bh in self.profile.detectMultiScale(cv2.flip(gray,1),**args)]
        out=[]
        for x,y,bw,bh in boxes:
            x0,y0=max(0,x),max(0,y); x1,y1=min(w,x+bw),min(h,y+bh)
            b=(x0,y0,x1-x0,y1-y0)
            if b[2]>0 and b[3]>0 and not any(iou(b,p)>0.28 for p in out): out.append(b)
        return sorted(out,key=lambda b:b[0])


def annotate(frame, boxes):
    for i,(x,y,w,h) in enumerate(boxes,1):
        cv2.rectangle(frame,(x,y),(x+w,y+h),(255,190,30),2)
        cv2.putText(frame,str(i),(x,max(20,y-6)),cv2.FONT_HERSHEY_SIMPLEX,.65,(255,190,30),2,cv2.LINE_AA)
    cv2.rectangle(frame,(0,0),(frame.shape[1],29),(20,20,20),-1)
    cv2.putText(frame,f'Deteccao: {len(boxes)} | IDs por quadro',(8,20),cv2.FONT_HERSHEY_SIMPLEX,.5,(255,255,255),1,cv2.LINE_AA)
    return frame


def preview(source, output, model=None, seconds=8):
    if seconds<=0 or seconds>30: raise ValueError('Duracao entre 0 e 30 segundos.')
    if Path(source).resolve()==Path(output).resolve(): raise ValueError('Nao sobrescreva a entrada.')
    detector=FaceDetector(model)
    cap=cv2.VideoCapture(str(source))
    writer=None; counts=[]
    try:
        fps=cap.get(cv2.CAP_PROP_FPS)
        if not cap.isOpened() or not 0<fps<=240: raise ValueError('Video invalido.')
        step=max(1,round(fps/6)); index=0
        while index<fps*seconds:
            ok,frame=cap.read()
            if not ok: break
            if index%step==0:
                boxes=detector.detect(frame); counts.append(len(boxes))
                if writer is None:
                    h,w=frame.shape[:2]; writer=cv2.VideoWriter(str(output),cv2.VideoWriter_fourcc(*'mp4v'),fps/step,(w,h))
                    if not writer.isOpened(): raise RuntimeError('Falha ao criar video.')
                writer.write(annotate(frame,boxes))
            index+=1
    finally:
        cap.release()
        if writer is not None: writer.release()
    if not counts: raise ValueError('Sem quadros.')
    return {'sampled_frames':len(counts),'frames_with_faces':sum(n>0 for n in counts),'max_faces_in_frame':max(counts),'total_detections':sum(counts)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('source'); p.add_argument('output'); p.add_argument('--model'); p.add_argument('--seconds',type=float,default=8)
    a=p.parse_args(); print(preview(a.source,a.output,a.model,a.seconds))
