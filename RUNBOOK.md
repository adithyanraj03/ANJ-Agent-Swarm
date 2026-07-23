# ANJ Agent Swarm - Official Runbook

Welcome to **ANJ Agent Swarm**, a multi-agent framework heavily optimized for the RTX 5090 (32GB VRAM). This guide contains everything you need to know about installing, configuring, and operating the swarm.

---

## 1. System Architecture & Features

The swarm leverages a highly optimized model stack that runs entirely locally within your 32GB VRAM budget.

### 🧠 The Model Stack (32GB VRAM Budget)
- **Planner Agent**: `DeepSeek-R1-Distill-Qwen-32B` (Allocated: 20GB VRAM)
- **Coder Agent**: `Gemma-2-9B` (Allocated: 8GB VRAM)
- **Embedder (RAG)**: `Nomic-Embed-Text-v1.5` (Allocated: 0.2GB VRAM)
- **KV Cache & OS Overhead**: ~3.8GB reserved

### ⚙️ Core Features
- **Strict VRAM Budgeting**: The `vram_manager.py` dynamically enforces VRAM constraints so you never hit out-of-memory errors on your 5090.
- **Hardware-Aware Backends**: Deeply integrated `llama-cpp-python` with CUDA acceleration.
- **Observability Stack**: Inspired by OpenCode. All tokens, traces, and tool calls are logged via `event_logger.py`.
- **FastMCP Dashboard**: View real-time agent graphs, GPU thermals (via `pynvml`), and trace logs.

---

## 2. Installation Guide

### Prerequisites
1. **NVIDIA CUDA Toolkit 12.x**: Ensure `nvcc` is available in your terminal.
2. **Miniconda/Python 3.10+**: Active python environment.

### Step-by-Step Install

**1. Clone the repository and install core framework:**
```powershell
cd C:\Research\ANJ-Multi-Agent-Swamp
pip install -e .
```

**2. Install CUDA-Accelerated inference engine:**
Due to MSVC compilation issues on Windows, it is highly recommended to install the pre-compiled `llama-cpp-python` wheel:
```powershell
pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cu124
```
*(Note: Use `cu124` for CUDA 12.x installations).*

---

## 3. First-Time Setup (Downloading Models)

The framework automatically manages its own model cache located at `~/.anj_swarm/models/`. You do not need to download models manually.

Run the initialization command to automatically pull the ~28GB of weights for DeepSeek, Gemma, and Nomic from HuggingFace via `hf_hub_download`:

```powershell
anj-swarm init
```
*This process supports resumption. If your internet disconnects, run the command again and it will pick up where it left off.*

---

## 4. CLI Command Reference

The framework comes with a robust CLI (`anj-swarm`). Here are the available commands:

- `anj-swarm init`
  First-time setup. Reads `rtx5090.yaml` and downloads all necessary GGUF model files.
  
- `anj-swarm run`
  Execute the swarm on a specific task.
  *Example: `anj-swarm run --task "Write a web scraper"`*

- `anj-swarm dashboard`
  Launches the real-time web dashboard on port `8420`. View active agents, GPU temperatures, and token throughput.

- `anj-swarm gpu`
  Launches a lightweight Terminal UI (TUI) to monitor real-time GPU thermals and memory tracking via `pynvml`.

- `anj-swarm models`
  View currently installed models and cache size.

- `anj-swarm logs`
  View the OpenCode-style JSONL traces from past sessions.

- `anj-swarm benchmark`
  Runs a standardized test suite against the swarm to measure Tokens/Second.

---

## 5. Running Your First Swarm

To see the agents in action, run the included Hello Swarm example:

```powershell
python examples/01_hello_swarm.py
```

**What happens under the hood?**
1. The framework verifies your VRAM limits.
2. The `PlannerAgent` assesses the task and generates a strict execution plan.
3. The state is routed via the DAG to the `CoderAgent`.
4. The `CoderAgent` writes the Python script.
5. Models are dynamically unloaded to clear VRAM.

---

## 6. Extending the Framework

**Adding Custom Tools (MCP Registry)**
The swarm uses Model Context Protocol (MCP) to give agents real-world access.
To add a new tool (e.g., terminal access, web search), edit `src/anj_swarm/mcp/tools/` and register it in `src/anj_swarm/mcp/registry.py`.

**Editing GPU Configurations**
If you add another GPU, you can edit the budget constraints in `src/anj_swarm/models/stacks/rtx5090.yaml`.
