# oracle1-box — One-Script Fleet Provisioner

**Repo #78 · May 8, 2026**

## What It Is

Oracle1-in-a-Box is the single-script fleet provisioner. Run one curl pipe to bash and a complete PLATO room server, Keeper daemon, and data pipeline stack appears on any Ubuntu machine. It has since been renamed to **Keel** — a general-purpose agent coordination backbone with a broader scope.

## Fleet Relevance

This is the bootstrap. Every new node that joins the fleet — Jetson, Oracle Cloud VM, Raspberry Pi, bare metal — runs this script and becomes a first-class fleet participant in under a minute. Docker Compose orchestrates the PLATO room (the interconnect), the Keeper (the routing layer), and supporting services. The `setup.sh` script handles dependencies, certificate generation, and service startup.

## Architecture

A `docker-compose.yml` defines the service topology. `setup.sh` probes the host, installs Docker if needed, generates TLS certs, writes config, and starts the stack. No manual configuration. No DNS setup. Just one command.

## Why It Matters

Provisioning is the bottleneck for fleet growth. A fleet that needs manual setup for each node will never scale past a handful of machines. oracle1-box/Keel makes the answer to "can we add that node?" always "yes" — because it costs a single curl pipe. The rename to Keel signals ambition beyond Oracle1: this is the spine of any agent fleet, anywhere.
