

    const roads = ["road1", "road2", "road3", "road4"];

    const $ = id => document.getElementById(id);

    let timer = null;

    let schedule = [];

    let phaseIndex = 0;

    let deadline = 0;

    let previewUrls = {};

    let completedRoads = new Set();


    // STEP 1: Create four road cards

    for (const road of roads) {

        $("dashboard").insertAdjacentHTML("beforeend", `

            <article class="road" id="${road}-card">

                <div class="road-header">

                    <h2>${road.toUpperCase()}</h2>

                    <span class="signal"
                          id="${road}-signal">
                        RED
                    </span>

                </div>

                <input type="file"
                       id="${road}-file"
                       name="${road}"
                       accept="image/jpeg,image/png"
                       required>

                <div class="preview">

                    <span class="placeholder"
                          id="${road}-placeholder">
                        Upload Road Image
                    </span>

                    <img id="${road}-image"
                         alt="${road} traffic image"
                         hidden>

                    <div class="traffic-light">

                        <div class="light red on"
                             id="${road}-red">
                        </div>

                        <div class="light yellow"
                             id="${road}-yellow">
                        </div>

                        <div class="light green"
                             id="${road}-green">
                        </div>

                    </div>

                </div>

                <div class="road-stats">

                    <div>
                        <small>Vehicles</small>
                        <h2 id="${road}-count">0</h2>
                    </div>

                    <div>
                        <small>Green Time</small>
                        <h2 id="${road}-duration">0s</h2>
                    </div>

                    <div>
                        <small>Countdown</small>
                        <h2 id="${road}-timer">--</h2>
                    </div>

                </div>

                <p class="categories"
                   id="${road}-categories">
                    Vehicle categories: --
                </p>

            </article>

        `);
    }


    // STEP 2: Display selected image previews

    function showImage(road, source) {

        if (previewUrls[road]) {

            URL.revokeObjectURL(previewUrls[road]);

            delete previewUrls[road];
        }

        $(road + "-image").src = source;

        $(road + "-image").hidden = false;

        $(road + "-placeholder").hidden = true;
    }


    for (const road of roads) {

        $(road + "-file").addEventListener(
            "change",
            function() {

                const file = this.files[0];

if (!file) return;

// Validate image type
const allowedTypes = [
    "image/jpeg",
    "image/png"
];

if (!allowedTypes.includes(file.type)) {

    alert("Please upload a JPG, JPEG or PNG image.");

    this.value = "";

                return;
            }

            // Validate image size
            const maxSize = 10 * 1024 * 1024;

            if (file.size > maxSize) {

                alert("Image size must not exceed 10 MB.");

                this.value = "";

                return;
            }

            const url = URL.createObjectURL(file);
                showImage(road, url);

                previewUrls[road] = url;
            }
        );
    }


    // STEP 3: Update a traffic light

    function setSignal(road, phase) {

        for (const color of ["red", "yellow", "green"]) {

            $(road + "-" + color).classList.toggle(
                "on",
                color === phase.toLowerCase()
            );
        }

        const colors = {
            RED: "#fb7185",
            YELLOW: "#facc15",
            GREEN: "#34d399"
        };

        $(road + "-signal").textContent = phase;

        $(road + "-signal").style.color = colors[phase];

        $(road + "-card").classList.toggle(
            "active",
            phase === "GREEN"
        );
    }


    function setAllRed() {

        for (const road of roads) {

            setSignal(road, "RED");

            $(road + "-timer").textContent = "--";
        }
    }


    function setInputsDisabled(disabled) {

        for (const road of roads) {

            $(road + "-file").disabled = disabled;
        }
    }


    // STEP 4: Display current signal sequence

    function renderSequence(activeRoad = null) {

        $("sequence").replaceChildren();

        const greenPhases = schedule.filter(
            item => item.phase === "GREEN"
        );

        for (const item of greenPhases) {

            const element = document.createElement("div");

            element.className = "sequence-item";

            element.textContent =
                `${item.road.toUpperCase()} — ${item.duration}s`;

            if (item.road === activeRoad) {

                element.classList.add("current");

            } else if (completedRoads.has(item.road)) {

                element.classList.add("completed");

                element.textContent += " ✓";
            }

            $("sequence").appendChild(element);
        }

        if (greenPhases.length === 0) {

            $("sequence").textContent =
                "No occupied roads detected.";
        }
    }


    // STEP 5: Upload images to FastAPI

    $("uploadForm").addEventListener(
        "submit",
        async function(event) {

            event.preventDefault();

            const formData = new FormData(this);

            $("startButton").disabled = true;

            setInputsDisabled(true);

            $("status").textContent =
                "Analyzing four images using YOLO...";

            try {

                const response = await fetch(
                    "/analyze-images",
                    {
                        method: "POST",
                        body: formData
                    }
                );

                const data = await response.json();

                if (!response.ok) {

                    throw new Error(
                        typeof data.detail === "string"
                            ? data.detail
                            : "Image analysis failed"
                    );
                }

                $("totalVehicles").textContent =
                    data.total_vehicles;

                // Display YOLO results

                for (const road of roads) {

                    const result = data.roads[road];

                    showImage(
                        road,
                        result.processed_image
                    );

                    $(road + "-count").textContent =
                        result.vehicle_count;

                    $(road + "-duration").textContent =
                        result.green_time + "s";

                    const categories = Object.entries(
                        result.categories
                    );

                    $(road + "-categories").textContent =
                        categories.length
                            ? categories.map(
                                ([name, count]) =>
                                    `${name}: ${count}`
                              ).join(" | ")
                            : "No vehicles detected";
                }

                schedule = data.schedule;

                updateAnalytics(data);

                startSimulation();

            } catch (error) {

                stopSimulation(error.message);
            }
        }
    );


    // STEP 6: Start automatic signal switching

    function startSimulation() {

        clearInterval(timer);

        completedRoads.clear();

        phaseIndex = 0;

        $("stopButton").disabled = false;

        renderSequence();

        if (schedule.length === 0) {

            stopSimulation("No vehicles detected");

            return;
        }

        nextPhase();

        timer = setInterval(updateCountdown, 100);
    }


    function nextPhase() {

        setAllRed();

        if (phaseIndex >= schedule.length) {

            stopSimulation("Simulation completed", true);

            return;
        }

        const phase = schedule[phaseIndex];

        deadline = performance.now()
            + phase.duration * 1000;

        $("activeRoad").textContent =
            phase.road ? phase.road.toUpperCase() : "--";

        $("currentPhase").textContent = phase.phase;

        if (phase.road) {

            setSignal(phase.road, phase.phase);
        }

        renderSequence(phase.road);

        updateCountdown();
    }


    // STEP 7: Countdown timer

    function updateCountdown() {

        const phase = schedule[phaseIndex];

        if (!phase) return;

        const remainingMs = Math.max(
            0,
            deadline - performance.now()
        );

        const remaining = Math.ceil(
            remainingMs / 1000
        );

        $("remainingTime").textContent =
            remaining + "s";

        $("status").textContent =
            phase.road
                ? `${phase.road.toUpperCase()} |
                   ${phase.phase} | ${remaining}s`
                : `ALL ROADS RED | ${remaining}s`;

        if (phase.road) {

            $(phase.road + "-timer").textContent =
                remaining + "s";
        }

        const progress =
            (remainingMs / (phase.duration * 1000)) * 100;

        $("progressBar").style.width =
            progress + "%";

        if (remainingMs <= 0) {

            if (phase.phase === "YELLOW") {

                completedRoads.add(phase.road);
            }

            phaseIndex++;

            nextPhase();
        }
    }


    // STEP 8: Stop simulation

    function stopSimulation(message, completed = false) {

        clearInterval(timer);

        timer = null;

        setAllRed();

        $("activeRoad").textContent = "--";

        $("currentPhase").textContent = "RED";

        $("remainingTime").textContent = "0s";

        $("progressBar").style.width = "0%";

        $("status").textContent = message;

        $("startButton").disabled = false;

        $("stopButton").disabled = true;

        setInputsDisabled(false);

        renderSequence();
    }


    $("stopButton").addEventListener(
        "click",
        function() {

            stopSimulation("Simulation stopped");
        }
    );
function createBarChart(containerId, items, maximum) {

    const container = $(containerId);

    container.replaceChildren();

    for (const item of items) {

        const row = document.createElement("div");

        row.className = "chart-row";

        const label = document.createElement("span");

        label.className = "chart-label";

        label.textContent = item.name;

        const track = document.createElement("div");

        track.className = "chart-track";

        const fill = document.createElement("div");

        fill.className = "chart-fill";

        const percentage = maximum > 0
            ? (item.count / maximum) * 100
            : 0;

        fill.style.width = percentage + "%";

        fill.style.background = item.color;

        const value = document.createElement("span");

        value.className = "chart-value";

        value.textContent = item.count;

        track.appendChild(fill);

        row.append(label, track, value);

        container.appendChild(row);
    }
}

function calculateCategories(data) {

    const categories = {
        car: 0,
        motorcycle: 0,
        bus: 0,
        truck: 0,
        bicycle: 0
    };

    for (const road of roads) {

        const roadCategories =
            data.roads[road].categories;

        for (const category in categories) {

            categories[category] +=
                roadCategories[category] || 0;
        }
    }

    return categories;
}

function updateAnalytics(data) {

    const trafficData = data.traffic_data;

    let maximum = 0;

    let busiestRoad = [];

    let occupiedRoads = 0;

    let total = 0;

    // Analyze all four roads

    for (const road of roads) {

        const count = trafficData[road];

        total += count;

        if (count > 0) {
            occupiedRoads++;
        }

        if (count > maximum) {

            maximum = count;

            busiestRoad = [road];

        } else if (count === maximum && count > 0) {

            busiestRoad.push(road);
        }
    }

    // Update summary statistics

    $("busiestRoad").textContent =
        busiestRoad.length
            ? busiestRoad.join(", ").toUpperCase()
            : "None";

    $("averageVehicles").textContent =
        (total / roads.length).toFixed(2);

    $("occupiedRoads").textContent =
        occupiedRoads + "/4";

    // Prepare road-wise chart data

    const roadItems = [];

    for (const road of roads) {

        roadItems.push({

            name: road.toUpperCase(),

            count: trafficData[road],

            color: busiestRoad.includes(road)
                ? "#f59e0b"
                : "#34d399"
        });
    }

    createBarChart(
        "roadChart",
        roadItems,
        maximum
    );

    // Calculate vehicle category totals

    const categories = calculateCategories(data);

    const colors = {
        car: "#60a5fa",
        motorcycle: "#c084fc",
        bus: "#facc15",
        truck: "#fb923c",
        bicycle: "#34d399"
    };

    const categoryItems = [];

    for (const category in categories) {

        categoryItems.push({

            name: category,

            count: categories[category],

            color: colors[category]
        });
    }

    createBarChart(
        "categoryChart",
        categoryItems,
        total
    );
}