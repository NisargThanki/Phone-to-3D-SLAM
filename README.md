# Phone to 3D SLAM

I'm building a monocular visual SLAM system from scratch in Python. A phone video goes in, and a 3D point map plus the camera's path come out.

SLAM means Simultaneous Localization And Mapping: working out where the camera is while building a map of what it sees, using images alone.

**Status:** stages 1 and 2 of 7 are done. Next is camera calibration.

## Progress

- [x] **Stage 1: Camera and features.** Find ORB points in every video frame
- [x] **Stage 2: Matching.** Pair points between two frames and remove wrong matches
- [ ] **Stage 3: Calibration.** Measure the phone camera and lens distortion
- [ ] **Stage 4: Two-view 3D.** Get the first 3D points from two frames
- [ ] **Stage 5: Tracking.** Follow the camera path through the whole video
- [ ] **Stage 6: Map and view.** Save a coloured 3D point cloud
- [ ] **Stage 7: Polish and demo.** Keyframes and bundle adjustment

## Stage 1: finding points

`features.py` reads the video and runs ORB on every second frame, looking for up to 2,000 points each time. The points gather on corners and edges, such as the buttons, sticks and D-pad.

<img src="outputs/frame.png" width="300" alt="ORB points drawn in green on a game controller">

## Stage 2: matching two frames

`match.py` matches ORB points between two frames, then cleans the matches in two steps:

1. **Ratio test (0.75):** keep a match only if it is clearly better than the second-best one
2. **RANSAC on the fundamental matrix:** keep only matches that fit one camera motion

In the example below, 1,689 raw matches went down to about 240.

<img src="outputs/stage2_before_after.png" width="600" alt="Matches before and after the ratio test and RANSAC">

## Experiment: which frames should I compare?

Taking a frame every 5 seconds can miss fast camera movement. `sample_test.py` compares that with picking a new frame before the matches drop too low.

| Method | Matches left after RANSAC, per pair |
|---|---|
| Fixed 5-second gap | 705, 14, 36 |
| By change, with a 5-second cap | 705, 155, 150, 177, 233 |

With the fixed gap, the weakest pair kept only 14 matches. Picking frames by change kept at least 150 in every pair. This is one test on one video.

<img src="outputs/sample_test.png" width="700" alt="Bar charts comparing fixed-gap and by-change frame picking">

## Run it

```bash
pip install -r requirements.txt
```

Put your own video in `data/` and change the file name in the script. My video is not included because it is too large for GitHub. The scripts resize frames to a portrait 9:16 shape, and the frame numbers in `match.py` and `sample_test.py` are for my video, so change those too.

```bash
python features.py
python match.py
python sample_test.py
```

Results are saved in `outputs/`.

## Built with

Python, OpenCV, NumPy and matplotlib
