# Bullinaria 2009 - Dual Weight Neural Network (Replica)
A Python-based replica of the paper "Envolved Dual Weight Architectures to Facilitate Incremental Learning", reengineering the origial C implementations using Clean Architecture and a real-time web dashboard.

##  About the Project

This project is a replication and reinterpretation of the paper:

> Bullinaria, J. A. (2009). Evolved Dual Weight Neural Architectures to Facilitate Incremental Learning.

The goal is to reproduce the incremental learning behavior using a dual-weight neural network:
- Fast weights (short-term memory)
- Slow weights (long-term memory)

Additionally, this implementation modernizes the original approach by:
- Using Python instead of C
- Applying Clean Architecture principles
- Providing real-time monitoring through a web interface

##  Architecture

The project follows a Clean Architecture approach:

- Domain: Core neural network logic and evolutionary algorithms
- Application: Use cases and orchestration
- Infrastructure: Data loading, event system, SSE
- Interfaces: CLI and Web (real-time dashboard)

## Features

- Dual-weight neural network (fast + slow weights)
- Incremental learning with batch-based training
- Evolutionary optimization
- Real-time training visualization (SSE)
- Modular and extensible architecture

## Tech Stack

- Python (core implementation)
- HTML, CSS, JavaScript (dashboard)
- Server-Sent Events (real-time updates)

## How to run

```bash
git clone https://github.com/LuisGH28/daul-weight-neural-network-.git
python3 run.py server 
or 
python3 run.py cli

if you run the server option you can view the dashboard in the following url: 
Dashboard: http://localhost:8765/

```

##  Author

Luis González  
Software Engineer | AI Master's Student
