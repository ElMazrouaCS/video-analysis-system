from app.utils.video_utils import extract_frames, resize_frame, get_video_info
import cv2

# Path to test video file
VIDEO_PATH = "videos/test.mp4"

# Test 1: Video metadata 
print("Video Info ")
info = get_video_info(VIDEO_PATH)
print(info)

# Test 2: Frame extraction 
print("\n Extracting Frames")
for i, frame in enumerate(extract_frames(VIDEO_PATH, skip_frames=30)):
    print(f"Frame {i}: {frame.shape}")
    
    # Display first extracted frame for visual validation
    if i == 0:
        cv2.imshow("Frame 0", frame)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    
    # Limit number of frames processed during test
    if i >= 5:
        break

print("\n Tests passed!")
