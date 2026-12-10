import cv2

from src.vehicle_detection import detect_vehicles
from src.vehicle_counting import count_vehicles


def main():

    cap = cv2.VideoCapture("data/videos/road1.mp4")

    if not cap.isOpened():
        print("Error: Unable to open video.")
        return

    frame_count = 0
    frame_interval = 10

    try:

        while True:

            ret, frame = cap.read()

            if not ret:
                print("Video completed.")
                break

            frame_count += 1

            # Skip unnecessary frames
            if frame_count % frame_interval != 0:
                continue

            # Detect vehicles
            result = detect_vehicles(frame)

            # Count vehicles
            category_count, total = count_vehicles(result)

            # Draw bounding boxes
            annotated_frame = result.plot()

            cv2.putText(
                annotated_frame,
                f"Total Vehicles: {total}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            cv2.imshow(
                "Road 1 - Vehicle Detection",
                annotated_frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()