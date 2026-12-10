import cv2
import threading
import time

from src.vehicle_detection import detect_vehicles
from src.vehicle_counting import count_vehicles
from src.live_signal_controller import live_signal_control
from src.dashboard import draw_signal


def detection_worker(
    latest_frames,
    annotated_frames,
    shared_data,
    lock,
    stop_event
):

    try:

        while not stop_event.is_set():

            # Get latest frames from all roads
            with lock:
                frames = latest_frames.copy()

            # Wait until all four videos are ready
            if len(frames) != 4:
                stop_event.wait(0.1)
                continue

            counts = {}
            processed_frames = {}

            for road, frame in frames.items():

                if stop_event.is_set():
                    return

                # Detect vehicles
                result = detect_vehicles(frame)

                # Count vehicles
                category_count, total = count_vehicles(result)

                counts[road] = total

                # Draw bounding boxes
                processed_frames[road] = result.plot()

            # Update shared results
            with lock:

                shared_data.update(counts)

                annotated_frames.update(processed_frames)

    except Exception:

        stop_event.set()
        raise

def main():

        roads = {
            "road1": "data/videos/road1.mp4",
            "road2": "data/videos/road2.mp4",
            "road3": "data/videos/road3.mp4",
            "road4": "data/videos/road4.mp4"
        }

        captures = {}
        latest_frames = {}
        annotated_frames = {}
        shared_data = {}

        signal_state = {
            "active_road": None,
            "phase": "RED",
            "remaining": 0
        }

        lock = threading.Lock()
        stop_event = threading.Event()

        threads = []

        frame_delays = {}
        next_read = {}

        show_detections = False

        try:

            # STEP 1: Open all four videos

            for road, path in roads.items():

                cap = cv2.VideoCapture(path)
                captures[road] = cap

                if not cap.isOpened():
                    print(f"Unable to open {road}")
                    return

                fps = cap.get(cv2.CAP_PROP_FPS)

                frame_delays[road] = 1 / fps if fps > 0 else 1 / 30

                next_read[road] = time.monotonic()

            # STEP 2: Create detection thread

            detection_thread = threading.Thread(
                target=detection_worker,
                kwargs={
                    "latest_frames": latest_frames,
                    "annotated_frames": annotated_frames,
                    "shared_data": shared_data,
                    "lock": lock,
                    "stop_event": stop_event
                }
            )

            # STEP 3: Create signal controller thread

            signal_thread = threading.Thread(
                target=live_signal_control,
                kwargs={
                    "shared_data": shared_data,
                    "signal_state": signal_state,
                    "lock": lock,
                    "stop_event": stop_event
                }
            )

            # STEP 4: Start background threads

            for thread in [detection_thread, signal_thread]:
                thread.start()
                threads.append(thread)

            # STEP 5: Main video playback loop

            while not stop_event.is_set():

                current_time = time.monotonic()

                for road, cap in captures.items():

                    if current_time < next_read[road]:
                        continue

                    ret, frame = cap.read()

                    # Restart video when it finishes

                    

                    if not ret:
                            print(f"Unable to restart {road}")
                            return

                    # Share the latest frame

                    with lock:
                        latest_frames[road] = frame

                    next_read[road] = current_time + frame_delays[road]

                # STEP 6: Read shared information

                with lock:

                    raw_frames = latest_frames.copy()
                    detected_frames = annotated_frames.copy()
                    traffic_data = shared_data.copy()
                    current_signal = signal_state.copy()

                # Wait until all four frames are available

                if len(raw_frames) != 4:
                    stop_event.wait(0.01)
                    continue

                frames = []

                # STEP 7: Prepare dashboard

                for road in roads:

                    if show_detections and road in detected_frames:
                        frame = detected_frames[road]
                        mode = "AI Snapshot"
                    else:
                        frame = raw_frames[road]
                        mode = "Video"

                    frame = cv2.resize(frame, (640, 360))

                    total = traffic_data.get(road, "Pending")

                    cv2.putText(
                        frame,
                        f"{road.upper()} | Vehicles: {total}",
                        (15, 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (255, 255, 255),
                        2
                    )

                    cv2.putText(
                        frame,
                        mode,
                        (15, 340),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

                    frame = draw_signal(
                        frame,
                        road,
                        current_signal
                    )

                    frames.append(frame)

                # STEP 8: Combine all four road videos

                top_row = cv2.hconcat([
                    frames[0], frames[1]
                ])

                bottom_row = cv2.hconcat([
                    frames[2], frames[3]
                ])

                dashboard = cv2.vconcat([
                    top_row, bottom_row
                ])

                cv2.imshow(
                    "Smart Traffic Management System",
                    dashboard
                )

                # STEP 9: Keyboard controls

                key = cv2.waitKey(10) & 0xFF

                if key == ord("q"):
                    break

                elif key == ord("d"):
                    show_detections = not show_detections

        finally:

            # STEP 10: Stop all threads safely

            stop_event.set()

            for thread in threads:
                thread.join()

            for cap in captures.values():
                cap.release()

            cv2.destroyAllWindows()

            print("\nSmart Traffic Management System stopped.")


if __name__ == "__main__":
    main()