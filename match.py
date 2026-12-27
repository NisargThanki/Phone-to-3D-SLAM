import cv2
import numpy as np

def get_frame(path, index):
    cap = cv2.VideoCapture(path)
    cap.set(cv2.CAP_PROP_POS_FRAMES, index)
    ok, frame = cap.read()
    cap.release()
    return cv2.resize(frame, (540, 960))

img1 = get_frame("data/IMG_0497.mov", 450)
img2 = get_frame("data/IMG_0497.mov", 750)
gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

orb = cv2.ORB_create(nfeatures=2000)
kps1, des1 = orb.detectAndCompute(gray1, None)
kps2, des2 = orb.detectAndCompute(gray2, None)
bf=cv2.BFMatcher(cv2.NORM_HAMMING)
knn=bf.knnMatch(des1,des2,k=2)
good = []
for pair in knn:
    if len(pair) < 2:      # some points only got 1 match, skip them
        continue
    m, n = pair            # m = best match, n = second best
    if m.distance < 0.75* n.distance:
        good.append(m)
pts1 = np.float32([kps1[m.queryIdx].pt for m in good])
pts2 = np.float32([kps2[m.trainIdx].pt for m in good])

F, mask = cv2.findFundamentalMat(pts1, pts2, cv2.FM_RANSAC, 1.0, 0.99)
inliers = [m for m, keep in zip(good, mask.ravel()) if keep]
inliers = sorted(inliers, key=lambda m: m.distance)

print("all:", len(knn), "good:", len(good), "inliers:", len(inliers))
vis = cv2.drawMatches(img1, kps1, img2, kps2, inliers[:100], None,
                      matchColor=(0, 255, 0), flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)
cv2.imwrite("outputs/stage2_matches.png", vis)
