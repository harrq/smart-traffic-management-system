import cv2


def draw_signal(frame, road, signal_state):

    active_road = signal_state["active_road"]
    phase = signal_state["phase"]
    remaining = signal_state["remaining"]

    signal = "RED"

    if road == active_road:
        signal = phase

    # BGR colour format
    red = (0, 0, 255)
    yellow = (0, 255, 255)
    green = (0, 255, 0)
    inactive = (60, 60, 60)

    height, width = frame.shape[:2]

    x = width - 35
    y = 35

    # Traffic light background
    cv2.rectangle(
        frame,
        (x - 22, y - 22),
        (x + 22, y + 100),
        (20, 20, 20),
        -1
    )

    # Red light
    cv2.circle(
        frame, (x, y), 15,
        red if signal == "RED" else inactive,
        -1
    )

    # Yellow light
    cv2.circle(
        frame, (x, y + 39), 15,
        yellow if signal == "YELLOW" else inactive,
        -1
    )

    # Green light
    cv2.circle(
        frame, (x, y + 78), 15,
        green if signal == "GREEN" else inactive,
        -1
    )

    colors = {
        "RED": red,
        "YELLOW": yellow,
        "GREEN": green
    }

    text = f"Signal: {signal}"

    if road == active_road:
        text += f" | {remaining}s"

    cv2.putText(
        frame,
        text,
        (15, 65),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        colors[signal],
        2
    )

    return frame