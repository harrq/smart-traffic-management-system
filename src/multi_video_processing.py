import cv2
import threading
from src.live_signal_controller import live_signal_control
from src.vehicle_detection import detect_vehicles
from src.vehicle_counting import count_vehicles
from src.dashboard import draw_signal

def main():

    roads = {
        "road1": "data/videos/road1.mp4",
        "road2": "data/videos/road2.mp4",
        "road3": "data/videos/road3.mp4",
        "road4": "data/videos/road4.mp4"
    }

    captures = {}
    traffic_data = {}
    frame_interval = 10
    shared_data = {}
    signal_state = {
    "active_road": None,
    "phase": "RED",
    "remaining": 0
      }

    lock = threading.Lock()

    stop_event = threading.Event()

    signal_thread = None

    try:

        # Step 1: Open all four videos
        for road, video_path in roads.items():

            captures[road] = cv2.VideoCapture(video_path)

            if not captures[road].isOpened():
                print(f"Unable to open {road}")
                return

        # Step 2: Continuous video processing
        while not stop_event.is_set():

            frames = []

            for road, cap in captures.items():

                # Step 3: Read and skip frames
                for _ in range(frame_interval):

                    ret, frame = cap.read()

                    if not ret:
                        print(f"{road} video completed.")
                        return

                # Step 4: Detect vehicles
                result = detect_vehicles(frame)

                # Step 5: Count vehicles
                category_count, total = count_vehicles(result)

                # Step 6: Update traffic data
                traffic_data[road] = total

                # Step 7: Draw bounding boxes
                annotated_frame = result.plot()

                # Resize for combined display
                annotated_frame = cv2.resize(
                    annotated_frame, (640, 360)
                )

                # Display road name and vehicle count
                cv2.putText(
                    annotated_frame,
                    f"{road.upper()} | Vehicles: {total}",
                    (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2
                )

                frames.append(annotated_frame)

            # Get a consistent copy of the current signal state
            with lock:
                current_signal = signal_state.copy()

            # Draw traffic signals on all four video frames
            for index, road in enumerate(roads):

                frames[index] = draw_signal(
                    frames[index],
                    road,
                    current_signal
                )

            # Step 8: Combine all four frames
            top_row = cv2.hconcat([frames[0], frames[1]])
            bottom_row = cv2.hconcat([frames[2], frames[3]])

            dashboard = cv2.vconcat([top_row, bottom_row])

            # Step 9: Display combined dashboard
            cv2.imshow("Smart Traffic Management System", dashboard)

                    # Share the latest complete traffic data
            with lock:
                shared_data.update(traffic_data)

                # Start signal controller only once
                if signal_thread is None:

                    signal_thread = threading.Thread(
                        target=live_signal_control,
                        kwargs={
                            "shared_data": shared_data,
                            "signal_state": signal_state,
                            "lock": lock,
                            "stop_event": stop_event
                        }
                    )

                    signal_thread.start()

            if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

    finally:

        # Stop background thread
        stop_event.set()

        if signal_thread is not None:
            signal_thread.join()

        # Release all video resources
        for cap in captures.values():
            cap.release()

        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()