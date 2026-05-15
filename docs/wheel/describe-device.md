# Describe Device — NL → Constraint Program → Firmware

**Repo #79 · May 8, 2026**

## What It Is

A browser-based prototype that creates an "aha moment" for everyday PLATO adoption. Type "I have a temperature sensor and a relay" in natural language, and the system parses it into a constraint program, verifies it with AC-3 arc consistency, generates a wiring diagram (SVG), simulates the device interactively, and offers downloadable ESP32 firmware — all in the browser, zero server required.

## Fleet Relevance

This is the onboarding ramp. Not everyone who builds a fleet device writes CUDA kernels or reads Verilog. The goal is a $5 ESP32 at a hardware store, a visit to makerlog.ai, a natural language description, and a downloaded firmware that gives the device a PLATO room — complete with constraint verification, self-diagnosis, and agent discoverability.

## Architecture

All logic runs client-side in a single HTML file. A JavaScript port of guard2mask (AC-3 CSP solver) verifies device constraints. Mustache templates parameterize the Arduino/ESP-IDF sketch for download. SVG wiring diagrams are generated inline from parsed sensor→actuator topologies. Example prompts cover temperature, motion, moisture, light, and humidity sensors.

## Why It Matters

This is the floor for fleet participation. If describing a device is harder than building it, nobody does it. Describe Device lowers the bar from "learn constraint theory" to "type a sentence." The 2030 vision is a world where 10 billion devices have PLATO rooms. This repo is the click-through demo that makes that vision feel inevitable.
