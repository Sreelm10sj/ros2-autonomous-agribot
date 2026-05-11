# 🚜 Autonomous Spot-and-Treat Swarm Rover

![ROS 2](https://img.shields.io/badge/ROS_2-Humble-22314E?style=for-the-badge&logo=ros)
![Python](https://img.shields.io/badge/Python-3.10-3776AB?style=for-the-badge&logo=python)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-00FFFF?style=for-the-badge&logo=ai)
![Gazebo](https://img.shields.io/badge/Gazebo-Simulation-FF8C00?style=for-the-badge)

## 📌 Problem Definition and Scope
Traditional agricultural spraying methods are largely open-loop and untargeted, resulting in significant chemical waste, environmental degradation, and inefficient resource allocation. Manual monitoring and operation are also highly labor-intensive. 

The scope of this project is to engineer an autonomous, closed-loop "Spot-and-Treat" agricultural rover using **ROS 2** and **Gazebo**. The system is designed to navigate crop rows autonomously, identify plants in real-time using computer vision, and independently trigger targeted left or right spray nozzles only when a weed is detected. The scope includes 3D simulation design, custom dataset generation, machine learning integration, and autonomous swath-planning navigation.

---

## 🚀 Work Completed So Far

### 1. Dataset Creation and Preparation
To ensure the computer vision model was highly robust, a hybrid dataset approach was utilized, combining both real-world and synthetic data:
* **Real-World Data:** A foundational dataset of real-world agricultural images was gathered to provide the baseline morphological features of crops and weeds.
* **Synthetic Data Generation:** Custom 3D models of crops and weeds were modeled from scratch using **Blender**. These models were integrated into a Python-based procedural farm generation script (`generate_farm.py`) that spawned randomized, slightly misaligned crop rows in Gazebo to mimic natural growth imperfections.
* **Annotation & Training:** Top-down camera feeds from the simulated Gazebo environment were captured and annotated using **Roboflow**. The synthetic simulation data was merged with the real-world dataset to train a highly accurate YOLOv8 object detection model capable of operating under dynamic lighting and movement conditions.

### 2. Rover Kinematics and Simulation Environment
* **URDF & Physics:** Developed a complete URDF/Xacro blueprint for the rover, featuring a balanced chassis, skid-steer drive system, and a 1.5m downward-facing sensor mast. High-friction coefficients (`mu1`, `mu2`) were tuned to realistically simulate tire grip on dirt.
* **Autonomous Steering:** Implemented an Odometry-based Proportional (P) controller. Instead of relying on visual lane-keeping, the rover continuously pulls its precise global coordinates from the Gazebo `/odom` topic, dynamically correcting cross-track error to lock onto mathematically exact Y-coordinate centerlines.

### 3. Computer Vision and Targeting Logic
* **Vision Node Integration:** The trained YOLOv8 model was integrated directly into a ROS 2 node, drawing bounding boxes and class IDs (Crop vs. Weed) over the live `cv_bridge` camera feed.
* **Spatial Filtering Algorithm:** Developed a "Tripwire and Blast Radius" logic system to handle targeting. A thin, 20-pixel virtual tripwire acts as a hardware interrupt to immediately stop the rover when a weed crosses it. A larger "Blast Radius" bounding box then evaluates the immediate area to determine whether the left nozzle, right nozzle, or both should be activated.

### 4. Final System, Integration, and Testing
* **Swath Planning & Headland Turns:** Engineered a dynamic swath-planning algorithm. The rover tracks the timestamp of the last detected plant; after 7 seconds of empty dirt, it autonomously triggers a U-turn sequence. The rover jumps 3.0 meters across the headland to skip adjacent rows, optimizing field coverage and preventing double-spraying.
* **Kinematic Calibration:** Through empirical testing, the skid-steer turning kinematics were precisely tuned to 3.57 seconds to force a 120-degree over-rotation, perfectly countering rotational dirt friction and aligning the rover for the next pass.
* **Dynamic Field Boundaries:** Implemented an exploration timeout. If the rover enters a new aisle and drives for 10 seconds without detecting any plants, it automatically recognizes the end of the field, calculates the total rows cleared, and safely shuts down operations.
* **Telemetry HUD:** Integrated a real-time, anti-aliased Heads-Up Display (HUD) using OpenCV. The UI overlays critical system telemetry directly onto the camera feed, including current GPS drift, target Y-coordinates, active nozzle status, and live treatment countdowns.

---

## 📂 Directory Structure

```text
rover_portfolio/
├── .gitignore
├── README.md                           <-- You are here
├── yolo_training/
│   ├── data.yaml                       # YOLO dataset configuration
│   ├── train_sim.py                    # Custom training pipeline script
│   └── yolov8n.pt                      # Base YOLOv8 Nano weights
└── swarm_ws/
    └── src/
        ├── rover_description/
        │   ├── launch/
        │   │   └── rover.launch.py     # Main Gazebo launch file
        │   ├── scripts/
        │   │   └── generate_farm.py    # Procedural 3D farm generator (Blender assets)
        │   ├── urdf/
        │   │   ├── rover.urdf.xacro    # Rover chassis and sensor mast blueprint
        │   │   └── gazebo_plugins.xacro # Skid-steer and camera drivers
        │   └── worlds/
        │       └── massive_farm.world  # Pre-configured Gazebo environment
        └── rover_vision/
            ├── best.pt                 # Fine-tuned YOLOv8 custom weights
            ├── package.xml             
            ├── setup.py                
            └── rover_vision/
                └── spot_and_treat.py   # MASTER NODE: Vision, Nav, & Logic
```

---

## 🛠️ Installation & Setup

### Prerequisites
* **OS:** Ubuntu 22.04 LTS
* **ROS Distribution:** ROS 2 Humble Hawksbill
* **Simulator:** Gazebo Classic (v11)
* **Python Packages:** `ultralytics`, `opencv-python`, `numpy`

### Build Instructions
1. Clone this repository and navigate to the ROS 2 workspace:
   ```bash
   cd ~/rover_portfolio/swarm_ws
   ```
2. Build the workspace using `colcon`:
   ```bash
   colcon build
   ```
3. Source the environment:
   ```bash
   source install/setup.bash
   ```

---

## 💻 Execution Guide

**Terminal 1: Launch the Physics Simulation**
First, generate a fresh, randomized agricultural field (e.g., 6 rows), then launch Gazebo:
```bash
python3 ~/rover_portfolio/swarm_ws/src/rover_description/scripts/generate_farm.py --rows 6
cd ~/rover_portfolio/swarm_ws
source install/setup.bash
ros2 launch rover_description rover.launch.py
```

**Terminal 2: Launch the Autonomous Brain**
Once the rover has spawned on the dirt path, launch the Master Vision & Navigation node:
```bash
cd ~/rover_portfolio/swarm_ws
source install/setup.bash
ros2 run rover_vision spot_and_treat
```

Watch the OpenCV HUD as the rover dynamically maps the field, targets weeds, executes headland turns, and automatically shuts down when the field is cleared!
