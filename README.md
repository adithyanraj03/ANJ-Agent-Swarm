<div align="center">

  <h1>ANJ-Multi-Agent-Swamp : A Local Multi-Agent Orchestration Framework for 32GB VRAM</h1>
  
  Adithya N Raj
</div>

<div align="center">

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Llama.cpp](https://img.shields.io/badge/Llama.cpp-Native-ee4c2c.svg)](https://github.com/ggerganov/llama.cpp)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.103+-009688.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

</div>

-----

Excited to introduce **ANJ-Multi-Agent-Swamp**, an open-source, highly observable multi-agent orchestration framework designed strictly for local hardware. Positioned as a premier lightweight multi-agent engine, it seamlessly coordinates massive reasoning models (like DeepSeek-R1-32B) and agile coding models (like Gemma-2-9B) entirely on a single 32GB VRAM GPU (e.g., RTX 5090).

- **Hyper-Optimized Local Execution**: Dynamically manages LLM backends via `llama.cpp` to fit incredibly complex, multi-stage reasoning and coding pipelines strictly within a 32GB VRAM budget without Out-Of-Memory (OOM) crashes.
- **Deep Observability & Telemetry**: Heavily inspired by OpenCode, it captures high-fidelity JSONL traces of every agent's internal monologue (`<think>` blocks), tool calls, and state transitions, making complex reasoning graphs easily debuggable.
- **Real-Time Interactive Dashboard**: Features a sleek, modern UI built with FastAPI, WebSockets, and D3.js. Watch your agents interact via a live node graph and stream beautifully stylized, markdown-rendered thoughts directly to your browser.

## 🎬 Dashboard Demo

![alt text](image.png)

<details open>
<summary style="font-size: 1.4em; color: #4169e1; font-weight: bold; cursor: pointer;">Click to hide: How The Agent Graph Works</summary>

# The Tri-Agent Architecture

<div align="center">
  <img src="assets/architecture.png" width="100%" alt="ANJ-Multi-Agent-Swamp Architecture Diagram" />
</div>

When you submit a complex task, it flows through our orchestrated **Tri-Agent Swarm**:

```mermaid
graph TD
    User([User Prompt]) --> Planner
    
    subgraph 32GB VRAM - RTX 5090
        Planner[Planner Agent<br><i>DeepSeek-R1-32B</i>]
        Coder[Coder Agent<br><i>Gemma-2-9B</i>]
        Verifier[Verifier Agent<br><i>DeepSeek-R1-32B</i>]
    end
    
    Planner -- Generates Architecture Plan --> Coder
    Coder -- Writes Implementation --> Verifier
    Planner -. Original Plan .-> Verifier
    Verifier -- Outputs Code Review --> Output([Final Reviewed Source Code])
```

### 1️⃣ **Planner Agent (DeepSeek-R1 32B)**
Takes the raw user task and writes a strict, structurally sound software architecture blueprint.

### 2️⃣ **Coder Agent (Gemma-2 9B)**
Reads the blueprint and writes the complete, fully-functional Python/JS implementation without stopping halfway.

### 3️⃣ **Verifier Agent (DeepSeek-R1 32B)**
Acts as an elite Senior Staff Engineer. It reads both the original plan and the newly generated code, rigorously verifying that the code perfectly implements the requested architecture, checking for critical bugs, security flaws, and edge cases.

</details>

## Installation & Setup

Set up a conda environment and install dependencies:

```bash
# 1. Clone the repository
git clone https://github.com/adithyanraj03/ANJ-Multi-Agent-Swamp.git
cd ANJ-Multi-Agent-Swamp

# 2. Create and activate a Conda environment
conda create -n anj-swarm python=3.10 -y
conda activate anj-swarm

# 3. Install requirements
pip install -e .
```

### Model Download
Ensure you have downloaded the required GGUF models to `~/.anj_swarm/models/`:
- `DeepSeek-R1-Distill-Qwen-32B-Q4_K_M.gguf` (~19.8 GB)
- `gemma-2-9b-it-Q4_K_M.gguf` (~5.7 GB)

## Execution & Inference

### Starting the Dashboard
To open the Swarm Telemetry Control Center (GUI), run:
```bash
anj-swarm dashboard
```
*Open `http://localhost:8000` in your browser. The dashboard provides a real-time D3.js node graph of the swarm execution, hardware metrics, and beautifully parsed markdown/thought logs.*

### Running a Swarm Task
In a separate terminal, trigger the swarm with a heavy software engineering task:
```bash
anj-swarm run "Develop a high-performance Python port scanner that uses asyncio to scan 65535 ports on a given IP address within 5 seconds. It must implement a custom timeout mechanism, bypass OS file descriptor limits, and output the open ports to a cleanly formatted JSON file."
```

## Architecture Details

### VRAM & Hardware Management
- **Strict Budgeting**: Real-time tracking of memory allocations prevents the simultaneous loading of models that exceed the 32GB budget.
- **Dynamic Swapping**: Rapidly loads and unloads models in and out of GPU memory using `llama.cpp` bindings when memory is constrained.

### Core Modules
- **`anj_swarm.core`**: The brain. Contains DAG builders for mapping agent workflows, base classes, and consensus handlers (Debate, MajorityVote).
- **`anj_swarm.gpu`**: The engine. Handles modular inference adapters, `pynvml` thermal tracking, and power scheduling.
- **`anj_swarm.observability`**: The tracer. Logs every action to JSONL and calculates real-time token throughput metrics.

## License

This project is released under the [GPLv3.0 License](LICENSE), suitable for both academic and commercial use.

## Contact

For questions or collaboration opportunities, please contact at adithyanraj03@gmail.com


