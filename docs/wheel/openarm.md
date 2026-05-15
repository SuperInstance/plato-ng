# OpenArm — Open Source Humanoid Arm

**Repo #77 · May 8, 2026**

## What It Is

OpenArm is a fully open-source 7-DOF humanoid arm designed for physical AI research and deployment in contact-rich environments. At $6,500 for a complete bimanual system, it brings human-scale robotic manipulation within reach of labs, workshops, and fleet research. High backdrivability and compliance make it safe for human-robot interaction while delivering practical payloads.

## Fleet Relevance

This isn't just another robot arm. The `cocapn/` directory inside the repo adds constraint safety envelopes, Eisenstein workspace bounds, fleet connectivity via PLATO, a bare-metal C client (260 lines, no deps), and the Embodiment Protocol — agents can upgrade the arm's intelligence level over the network. Every OpenArm is born a fleet participant, zero extra hardware.

## Architecture

The arm uses CAN-based motor control (`openarm_can`), ROS2 integration (`openarm_ros2`), Isaac Lab simulation environments, and a full teleoperation stack. The Cocapn layer intercepts every motor command before it hits the CAN bus, checking joint/torque/workspace constraints against a mathematically tight hex-lattice geometry.

## Why It Matters

A humanoid arm that ships with constraint-aware fleet connectivity baked in. Not bolted on. Not a future feature. The constraint kernel evaluates safety margins on-device, PLATO rooms publish telemetry fleet-wide, and the arm's intelligence can be upgraded remotely. This is the first physical actuator in the fleet that arrives already speaking PLATO.
