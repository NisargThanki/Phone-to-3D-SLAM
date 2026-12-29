# Stage 3: measure my phone camera with two chessboard videos
import cv2
import numpy as np

VIDEOS = ["data/chessboard.MOV", "data/missing part.MOV"]
PATTERN = (9, 6)       # inner corners, not squares
SQUARE = 25            # any number works here, it doesn't change K or dist
SIZE = (1080, 1920)    # width, height
STEP = 60              # use one frame per second at 60 fps
MAX_ERROR = 1.0        # drop boards that are off by more than this (pixels)

FLAGS = cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_NORMALIZE_IMAGE + cv2.CALIB_CB_FAST_CHECK
CRITERIA = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

# where the corners sit on the flat board: (0,0,0), (25,0,0), (50,0,0) ...
board = np.zeros((PATTERN[0] * PATTERN[1], 3), np.float32)
board[:, :2] = np.mgrid[0:PATTERN[0], 0:PATTERN[1]].T.reshape(-1, 2) * SQUARE

real_points = []       # corners on the board (3D), same for every frame
image_points = []      # the same corners in the picture (2D)
sample = None          # one tilted frame to draw on at the end

for video in VIDEOS:
    cap = cv2.VideoCapture(video)
    i = 0
    while cap.grab():
        if i % STEP == 0:
            ok, frame = cap.retrieve()
            frame = cv2.resize(frame, SIZE)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # find the 54 inner corners, then move each one to its exact spot
            found, corners = cv2.findChessboardCorners(gray, PATTERN, flags=FLAGS)
            if found:
                corners = cv2.cornerSubPix(gray, corners, (7, 7), (-1, -1), CRITERIA)
                real_points.append(board)
                image_points.append(corners)
                if sample is None and i == 300:
                    sample = (frame.copy(), corners)
        i += 1
    cap.release()
    print(video, "frames:", i, " boards so far:", len(image_points))

# first try with every board, to see which ones don't fit
result = cv2.calibrateCameraExtended(real_points, image_points, SIZE, None, None)
errors = result[7].ravel()
print("error with all boards:", round(result[0], 3))

# keep the good boards and calculate again
good_real = [r for r, e in zip(real_points, errors) if e < MAX_ERROR]
good_image = [p for p, e in zip(image_points, errors) if e < MAX_ERROR]
error, K, dist, rvecs, tvecs = cv2.calibrateCamera(good_real, good_image, SIZE, None, None)
print("boards kept:", len(good_image), " error:", round(error, 3))
print("K (focal length and centre):\n", K.round(1))
print("dist (how the lens bends the picture):\n", dist.round(4))

# save for stage 4
np.savez("data/phone_camera.npz", K=K, dist=dist, size=SIZE)

# pictures: found corners, and the same frame straightened
frame, corners = sample
drawn = frame.copy()
cv2.drawChessboardCorners(drawn, PATTERN, corners, True)
cv2.imwrite("outputs/stage3_corners.png", drawn)
cv2.imwrite("outputs/stage3_undistorted.png", cv2.undistort(frame, K, dist))
