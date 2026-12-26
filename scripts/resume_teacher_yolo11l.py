from ultralytics import YOLO

model = YOLO(r"D:\work\lsy\tea_shoot\runs\teacher_yolo11l_300ep_gpu2\weights\last.pt")
model.train(resume=True)
