# Does taking frames at a fixed gap miss fast changes?
# Same settings as match.py: ORB 2000, ratio test 0.75, RANSAC 1.0 px
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

VIDEO = "data/IMG_0497.mov"
STEP = 10          # look at every 10th frame
GAP = 300          # fixed gap: 5 seconds at 60 fps
CLEAN_END = 940    # after this my hand comes into the picture
KEEP_ABOVE = 150   # by change: take a new frame before the link drops below this

orb = cv2.ORB_create(nfeatures=2000)
bf = cv2.BFMatcher(cv2.NORM_HAMMING)

# 1. read the video once, keep points and descriptors
feats = {}
cap = cv2.VideoCapture(VIDEO)
i = 0
while cap.grab():
    if i % STEP == 0:
        ok, frame = cap.retrieve()
        gray = cv2.cvtColor(cv2.resize(frame, (540, 960)), cv2.COLOR_BGR2GRAY)
        feats[i] = orb.detectAndCompute(gray, None)
    i += 1
cap.release()
last = max(feats)

def count(a, b):
    """matches left after the ratio test, and after RANSAC"""
    kps1, des1 = feats[a]
    kps2, des2 = feats[b]
    good = []
    for pair in bf.knnMatch(des1, des2, k=2):
        if len(pair) == 2 and pair[0].distance < 0.75 * pair[1].distance:
            good.append(pair[0])
    if len(good) < 8:
        return len(good), 0
    pts1 = np.float32([kps1[m.queryIdx].pt for m in good])
    pts2 = np.float32([kps2[m.trainIdx].pt for m in good])
    F, mask = cv2.findFundamentalMat(pts1, pts2, cv2.FM_RANSAC, 1.0, 0.99)
    if F is None or mask is None:      # RANSAC found no motion, the mask means nothing
        return len(good), 0
    return len(good), int((mask.ravel() == 1).sum())

# 2. fixed gap, whole video
print("FIXED GAP, 5 seconds")
fixed = []
for a in range(0, last - GAP + 1, GAP):
    good, inl = count(a, a + GAP)
    fixed.append((a, a + GAP, inl))
    note = "" if a + GAP <= CLEAN_END else "   (hand in this part)"
    print(f"  {a:4d} -> {a+GAP:4d}   ratio {good:4d}   RANSAC {inl:4d}{note}")

# 3. by change, with a 5 second cap, only the part without my hand
print("\nBY CHANGE, frames 0 to", CLEAN_END)
change, key, prev = [], 0, 0
for f in range(STEP, CLEAN_END + 1, STEP):
    n = count(key, f)[1]
    if n < KEEP_ABOVE and prev != key:
        change.append((key, prev, count(key, prev)[1]))
        key = prev
    elif f - key >= GAP:
        change.append((key, f, n))
        key = f
    prev = f
if key != prev:
    change.append((key, prev, count(key, prev)[1]))
for a, b, n in change:
    print(f"  {a:4d} -> {b:4d}   gap {(b-a)/60:.1f} s   RANSAC {n:4d}")

# 4. picture
fig, ax = plt.subplots(1, 2, figsize=(11, 5), sharey=True)
clean = [r for r in fixed if r[1] <= CLEAN_END]
for x, rows, title, col in ((ax[0], clean, "Fixed gap: one frame every 5 s", "#d9534f"),
                            (ax[1], change, "By change, with a 5 s cap", "#2e9e5b")):
    bars = x.bar([f"{a}\nto {b}" for a, b, _ in rows], [r[2] for r in rows], color=col)
    x.bar_label(bars, padding=3)
    x.set_title(title)
    x.set_xlabel("frames")
    x.spines[["top", "right"]].set_visible(False)
ax[0].set_ylabel("matches left after RANSAC")
fig.tight_layout()
fig.savefig("outputs/sample_test.png", dpi=150)
