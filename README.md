# Gesture_control_Drone
This repository presents a project - vision-based hand gesture control system for a quadcopter drone using computer vision and machine learning techniques.

# About Project 
The project utilizes a webcam to
capture real-time video frames and employs the MediaPipe framework to detect and
track hand landmarks. By analyzing the spatial positions of key hand points, different
gestures such as open palm, fist, and hand movement are interpreted as flight
commands for the drone. The right hand is used to control directional movements
including forward, backward, left, and right motion, while the left hand controls
altitude based on the distance between selected hand landmarks. A smoothing filter
and proportional–derivative (PD) stabilization mechanism are incorporated to reduce
abrupt motion and ensure stable flight behavior. Additionally, safety mechanisms such
as automatic landing when no hand is detected and gesture-based takeoff and landing
commands are implemented to prevent unintended drone movements. The drone
communicates with the control system through a wireless UDP connection, enabling
real-time command transmission with minimal latency. The proposed approach
provides a natural and user-friendly interface that eliminates the need for traditional
remote controllers. Experimental results demonstrate that the system can reliably
interpret gestures and control the drone with improved stability and responsiveness in
indoor environments. This work highlights the potential of computer vision–based
human–machine interaction for unmanned aerial vehicle control and opens
opportunities for applications in surveillance, smart robotics, and assistive
technologies.

# System Implementation
The proposed vision-based hand gesture controlled drone system was implemented
using a combination of computer vision, machine learning frameworks, and wireless
communication technologies. The implementation consists of software modules for
gesture detection and hardware components for drone communication and control.
The system was developed using Python programming language, which provides
extensive libraries for image processing and real-time computer vision. The OpenCV
library was used for capturing real-time video frames from the webcam and
performing basic image processing operations. The MediaPipe Hands framework
was used to detect and track hand landmarks in real time. MediaPipe provides a pre-
trained machine learning model capable of detecting 21 key points of the human
hand, which enables accurate gesture recognition.
The implementation process begins by initializing the webcam and capturing live
video frames. Each frame is processed by the MediaPipe model to detect the hand and
extract landmark coordinates. These coordinates are then analyzed to determine the
gesture performed by the user.
The gesture recognition algorithm calculates the relative positions and distances
between specific hand landmarks to identify gestures such as open palm, closed fist,
and directional movements. Based on the detected gesture, the system generates
corresponding drone control commands such as takeoff, landing, forward motion,
backward motion, and lateral movement.
To ensure stable drone movement, a smoothing mechanism and
proportional–derivative (PD) controller were implemented. This reduces sudden
fluctuations in command values and improves the stability of the drone during flight.
Once the command is generated, it is transmitted to the drone using UDP-based
wireless communication over Wi-Fi. The drone receives these commands through its
communication interface and processes them using the onboard flight controller. The
flight controller adjusts the speed of individual motors to execute the desired
movement.
A safety mechanism was also implemented in the system. If the hand is not detected
in the camera frame for a predefined duration, the system automatically triggers a
landing command to prevent uncontrolled drone movement.
