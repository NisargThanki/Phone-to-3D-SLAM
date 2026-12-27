import cv2

cap = cv2.VideoCapture("data/IMG_0497.mov")
fourcc = cv2.VideoWriter_fourcc(*"mp4v")
writer = cv2.VideoWriter("outputs/stage1_orb.mp4", fourcc, 60 , (1080, 1920))
print("writer open:", writer.isOpened())

orb = cv2.ORB_create(nfeatures=2000)

i = 0
while True:
    ok, frame = cap.read()
    if not ok:
        break
    i += 1
    if i % 2:              # skip every second frame
        continue
    small = cv2.resize(frame, (1080, 1920))
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

    kps, des = orb.detectAndCompute(gray, None)
    out = cv2.drawKeypoints(small, kps, None, color=(0, 255, 0))
    print(i, len(kps))
    writer.write(out)
    cv2.imwrite("outputs/frame.png", out)
cap.release()
writer.release()
print("done")