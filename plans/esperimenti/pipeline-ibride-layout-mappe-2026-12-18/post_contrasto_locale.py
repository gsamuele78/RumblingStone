import cv2
def post(src,dst):
    im=cv2.imread(src); lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB); l,a,b=cv2.split(lab)
    l=cv2.createCLAHE(clipLimit=2.5,tileGridSize=(8,8)).apply(l); im=cv2.cvtColor(cv2.merge([l,a,b]),cv2.COLOR_LAB2BGR)
    bl=cv2.GaussianBlur(im,(0,0),2.0); im=cv2.addWeighted(im,1.6,bl,-0.6,0); cv2.imwrite(dst,im)
