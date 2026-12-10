Smart Traffic Management System (STMS)
An AI-powered, image-based traffic signal simulation that uses computer vision to detect vehicles, compare traffic across four roads and allocate green signal durations automatically.

The web application combines YOLO11 Nano, OpenCV, FastAPI, and a responsive HTML, CSS and JavaScript dashboard. Users upload four traffic images, view annotated detections and watch a complete signal cycle with countdowns.
This is an educational software simulation, not a controller for physical traffic lights.

Features
- Upload and preview four road images (JPG, JPEG or PNG).
- Detect cars, motorcycles, buses, trucks and bicycles using YOLO11.
- Display bounding boxes, vehicle counts and category-wise statistics for each road.
- Prioritize roads according to their detected vehicle counts.
- Allocate green signal durations with automatic green, yellow and all-red transitions.
- Serve each occupied road once per image simulation, skipping roads with no detected vehicles.
- Display traffic analytics, signal sequence and countdown timers.
- Start, stop and reset the simulation through a responsive web interface.
- Process current inputs without a database or permanent result history.
The repository also includes standalone Python/OpenCV video-monitoring prototypes. Video uploads and video-based control in the web application are deferred.
Technology stack
Component	Technology
Programming language	Python 3.12
Object detection	Ultralytics YOLO11 Nano (yolo11n.pt)
Image processing	OpenCV, NumPy
Backend	FastAPI, Uvicorn, Pydantic
Frontend	HTML5, CSS3, JavaScript
File uploads	python-multipart
Package management	uv
Version control	Git, GitHub
Database	None


System architecture
```mermaid
flowchart TD
    A[Upload four road images] --> B[FastAPI upload endpoint]
    B --> C[Validate and decode images with OpenCV]
    C --> D[YOLO11 vehicle detection]
    D --> E[Category-wise vehicle counting]
    E --> F[Congestion analysis]
    F --> G[Build signal schedule]
    D --> H[Annotated images]
    E --> I[JSON response]
    G --> I
    H --> I
    I --> J[Browser dashboard]
    J --> K[Automatic countdown and signal switching]
    J --> L[Traffic analytics]
```
The backend performs detection, counting and scheduling. The browser displays the processed images and runs the signal countdown using JavaScript. No WebSocket or database is required for the current image-based implementation.
Signal allocation algorithm
The system selects the road with the highest detected vehicle count among roads that have not yet received a green signal during the current simulation.

For a road with n detected vehicles:
Green duration = 0 seconds                     if n = 0
Green duration = min(60, max(10, 2 × n)) seconds if n > 0
Parameter	Value
Green time per vehicle	2 seconds
Minimum green time for an occupied road	10 seconds
Maximum green time	60 seconds
Yellow phase	3 seconds
All-red phase	2 seconds


After each road is served, the algorithm removes it from the remaining schedule. Once every occupied road has received its turn, the simulation ends with all signals red.
Example
Road	Detected vehicles	Green duration	Service order
Road 1	20	40 s	3
Road 2	24	48 s	1
Road 3	17	34 s	4
Road 4	22	44 s	2


Total detected vehicles: 83
Signal order: Road 2 → Road 4 → Road 1 → Road 3
Total cycle duration: 186 seconds (including yellow and all-red phases after each occupied road).

These counts are an example; actual results depend on the uploaded images and model predictions.
Project structure
Key files and directories:
smart-traffic-management-system/
├── backend/
│   ├── __init__.py
│   └── app.py
├── frontend/
│   ├── index.html
│   ├── image.html
│   ├── css/
│   │   ├── home.css
│   │   └── style.css
│   └── js/
│       └── script.js
├── src/
│   ├── __init__.py
│   ├── vehicle_detection.py
│   ├── vehicle_counting.py
│   ├── congestion_analysis.py
│   ├── signal_controller.py
│   ├── image_simulation.py
│   ├── video_processing.py
│   ├── multi_video_processing.py
│   ├── realtime_video_processing.py
│   ├── live_signal_controller.py
│   └── dashboard.py
├── data/
│   ├── images/
│   └── videos/
├── main.py
├── pyproject.toml
├── uv.lock
├── .gitignore
└── README.md
Getting started
Prerequisites
- Python 3.12 or a compatible version specified in pyproject.toml.
- uv package manager.
- Git and a modern web browser.
- Internet access for initial dependency and model-weight downloads, if not already available locally.
1. Clone the repository
git clone https://github.com/harrq/smart-traffic-management-system.git
cd smart-traffic-management-system
2. Install dependencies
uv sync
On Windows, if installation fails because of a OneDrive hardlink issue, use PowerShell:
uv sync --link-mode=copy
The project uses CPU inference. A dedicated GPU is not required for the current local demonstration. The YOLO weights may be downloaded automatically on first initialization if they are not already available.
3. Start the backend
Run from the project root:
uv run uvicorn backend.app:app --reload
4. Open the application
Page	URL
Home	http://127.0.0.1:8000/
Traffic dashboard	http://127.0.0.1:8000/image
Interactive API documentation	http://127.0.0.1:8000/docs
Health check	http://127.0.0.1:8000/health


Upload one traffic image for each road, click Start Simulation, and observe the detections, counts, analytics and automatic signal sequence. Click Stop to end a running simulation or Reset to clear the page.
API reference
Method	Endpoint	Description
GET	/	Home page
GET	/image	Traffic dashboard
GET	/health	Backend health status
POST	/analyze-traffic	Calculate a signal allocation from manually supplied counts
POST	/analyze-images	Analyze four uploaded images and return the signal schedule


Analyze traffic counts
POST /analyze-traffic accepts a JSON request:
{
  "road1": 20,
  "road2": 24,
  "road3": 17,
  "road4": 22
}
The response includes the selected road, its vehicle count, initial signal states and allocated green time.
Analyze uploaded images
POST /analyze-images accepts multipart/form-data with four required fields: road1, road2, road3, and road4.

The response contains:
- Total detected vehicles and per-road counts.
- Initial selected road and signal allocation.
- Per-road category counts, green durations and Base64-encoded annotated images.
- Complete green, yellow and all-red schedule.
Use the interactive /docs page to test both APIs. The current interface accepts JPEG and PNG files up to 10 MiB each. Backend decoding and size checks provide basic validation.
Testing
Recommended checks before publishing a deployment:
- [ ] All four images can be uploaded and previewed.
- [ ] Annotated images, vehicle categories and analytics are displayed.
- [ ] Only one road receives a green signal at a time.
- [ ] Each occupied road receives one turn; empty roads are skipped.
- [ ] Minimum and maximum green durations are enforced.
- [ ] Yellow and all-red transitions have the configured durations.
- [ ] Equal vehicle counts and all-empty roads are handled.
- [ ] Stop and Reset work correctly.
- [ ] Invalid and oversized uploads are rejected.
- [ ] The layout works on desktop and mobile screens.
Limitations
- Vehicle counts are estimates from individual static images, not measured queue lengths, vehicle trajectories or traffic flow rates.
- Images do not change as the simulated signals switch; actual vehicles are not controlled by the application.
- The pretrained model has no dedicated ambulance class.
- Detection quality depends on image resolution, camera angle, lighting and occlusion.
- Browser countdowns may be delayed when a tab is inactive.
- The current upload API is intended for a local prototype; additional request limits and security hardening are needed before public deployment.
Future scope
- Four-road video uploads and live web-based traffic monitoring.
- WebSocket-based live updates.
- Emergency vehicle recognition and priority scheduling.
- Waiting-time and fairness-aware signal scheduling for continuous traffic.
- Vehicle tracking and CCTV integration.
No database or historical-result storage is planned for the current version.
Screenshots
Application screenshots can be added here once captured from the running dashboard.

Suggested screenshots: home page, four-road YOLO detection dashboard, active signal countdown and traffic analytics.
Project purpose
This project demonstrates how artificial intelligence, computer vision, backend APIs and web development can be combined to simulate adaptive traffic management.
