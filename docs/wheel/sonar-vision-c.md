# Repo #95: sonar-vision-c

**Tagline:** Underwater acoustics physics engine — in C, for embedded.

**Cloned from:** `SuperInstance/sonar-vision-c` (May 9, 2026)

## What It Is

The C implementation of Cocapn's SonarVision underwater acoustics engine. Depth sounder pings feed a physics model that predicts underwater geometry — no cameras needed. Runs on Jetson, Raspberry Pi, or any POSIX system. Pure math, no Python, no PyTorch.

## Key Components

- **`sonar_physics.c/h`** — Sound-speed computation (temperature/salinity/depth → m/s), absorption coefficients, attenuation
- **`main.c`** — Entry point, NMEA sentence parser for `$SDDBT` depth strings
- **`Makefile`** — Native build, ARM cross-compile, test target

## Why It Matters

This is the **underwater acoustics layer of the Cocapn identity**. SonarVision isn't just a product name — it's the physics of how the fleet senses the water column. Every vessel that navigates by sound signature runs through this engine. Repo #95 grounds the entire SuperInstance fleet in real maritime physics.

## Place in the Fleet

- Domain: hardware/embedded
- Depends on: nothing external
- Depended by: `sonar-vision` (Python wrapper), `sensor-plato-bridge`, `JetsonClaw1-vessel`
- Related: the NMEA parser chain, sensor fusion pipeline

## Rebirth

The C core stays lean and portable. Future iterations should add: adaptive sound-speed profiles (seasonal thermocline), bottom-type classification, fish-school scatter modeling, and direct PLATO tile output for real-time fleet sharing.
