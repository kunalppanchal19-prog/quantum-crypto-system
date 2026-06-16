# ⚛️ Quantum Computing & Cryptography Breaking System

> A from-scratch quantum computer simulator that breaks RSA encryption, performs quantum-safe key distribution, and demonstrates the core principles of quantum computing — no Qiskit, just NumPy.

---

## 📖 Overview

This project is a **complete quantum computer simulator built entirely from scratch** using only NumPy — no external quantum libraries such as Qiskit are used. Every qubit, gate, and measurement is implemented with raw linear algebra.

On top of this simulator, the project demonstrates some of the most important results in quantum computing and cryptography:

- 🔓 **Breaking RSA encryption** using **Shor's Algorithm** (integer factorization).
- 🛡️ **Quantum-safe key distribution** using the **BB84 protocol**, including eavesdropper detection.
- 🔎 **Quantum search** using **Grover's Algorithm**, achieving a quadratic speedup over classical search.
- 🌀 **Core quantum concepts** — qubits, quantum gates, superposition, entanglement (Bell states), and measurement.

Everything is exposed through a **FastAPI** REST backend and visualized through a modern, dark-themed **React** dashboard.

---

## ✨ Features

- **Qubit Simulator** — quantum state vectors built from scratch with NumPy.
- **Quantum Gates** — Hadamard (H), Pauli-X (NOT), and Pauli-Z gates.
- **Measurement & Superposition** — probabilistic collapse of quantum states.
- **Quantum Entanglement** — generation of Bell states.
- **BB84 Quantum Key Distribution** — secure key exchange with eavesdropper (Eve) detection.
- **Shor's Algorithm** — factorization of integers to break RSA encryption.
- **Grover's Algorithm** — quantum search across an unsorted list.
- **FastAPI Backend** — all algorithms exposed as clean REST API endpoints.
- **React Dashboard** — a responsive, modern dark-themed UI to run and visualize every algorithm.

---

## 🧰 Tech Stack

| Layer        | Technologies                              |
| ------------ | ----------------------------------------- |
| **Backend**  | Python · NumPy · FastAPI · Uvicorn        |
| **Frontend** | React · Vite · Axios                      |
| **Quantum**  | ⚠️ **Built from scratch — NO Qiskit or any external quantum library** |

---

## 📂 Project Structure

```
quantum-crypto-system/
│
├── backend/                 # Python quantum simulator + REST API
│   ├── qubit.py             # Qubit / quantum state vector simulator
│   ├── gates.py             # Quantum gates (Hadamard, Pauli-X, Pauli-Z)
│   ├── measurement.py       # Measurement & superposition collapse
│   ├── entanglement.py      # Quantum entanglement (Bell states)
│   ├── bb84.py              # BB84 Quantum Key Distribution protocol
│   ├── shor.py              # Shor's Algorithm (RSA factorization)
│   ├── grover.py            # Grover's Algorithm (quantum search)
│   ├── api.py               # FastAPI app exposing all algorithms
│   └── requirements.txt     # Python dependencies
│
├── frontend/                # React + Vite dashboard
│   ├── src/
│   │   ├── App.jsx          # Main dashboard component
│   │   ├── App.css          # Dark quantum theme styles
│   │   └── main.jsx         # React entry point
│   └── package.json         # Frontend dependencies
│
└── README.md
```

---

## ⚙️ Installation & Setup

> **Note:** Both servers must run **at the same time** — the backend on port **8000** and the frontend on port **5173**.

### 🐍 1. Backend (FastAPI)

```bash
# Move into the backend folder
cd backend

# Create a virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On macOS / Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the API server (runs on http://127.0.0.1:8000)
uvicorn api:app --reload
```

### ⚛️ 2. Frontend (React + Vite)

```bash
# In a new terminal, move into the frontend folder
cd frontend

# Install dependencies
npm install

# Start the dev server (runs on http://localhost:5173)
npm run dev
```

Once both are running, open **http://localhost:5173** in your browser. 🚀

---

## 🔌 API Endpoints

Base URL: `http://127.0.0.1:8000`

| Method | Endpoint                              | Description                                                              |
| ------ | ------------------------------------- | ----------------------------------------------------------------------- |
| `GET`  | `/shor/{number}`                      | Factorizes a number using Shor's Algorithm — breaks RSA encryption.     |
| `GET`  | `/grover/{n_items}/{secret_index}`    | Searches an unsorted list of size `n_items` for a hidden index.         |
| `GET`  | `/bb84/{n}/{eavesdropper}`            | Runs BB84 key distribution with `n` qubits; `eavesdropper` = `true`/`false`. |
| `GET`  | `/hadamard`                           | Applies a Hadamard gate to demonstrate superposition.                   |

---

## 🧠 How It Works

- **🔓 Shor's Algorithm** — Finds the prime factors of a number `N`. Since RSA security relies on the difficulty of factoring large numbers, recovering these factors effectively *breaks* RSA encryption.

- **🛡️ BB84 Protocol** — Two parties exchange a secret key encoded in qubits. Any eavesdropper (Eve) inevitably disturbs the quantum states, raising the error rate and revealing her presence — guaranteeing secure key distribution.

- **🔎 Grover's Algorithm** — Searches an unsorted list of `N` items in roughly `√N` steps instead of `N`, providing a quadratic speedup over classical search by amplifying the probability of the correct answer.

---

## 📝 Implementation Note

The quantum **period-finding** step in Shor's Algorithm is **simulated classically** in this project. On a real quantum computer, this step would be performed using the **Quantum Fourier Transform (QFT)** — the classical simulation here faithfully represents the *result* that quantum hardware would produce.

---

## 👤 Author

**Kunal**
B.Tech CSE
Drs. Kiran & Pallavi Patel Global University (KPGU), Vadodara

---

<p align="center">⚛️ Built from scratch with NumPy — exploring the quantum future of computing & cryptography. ⚛️</p>
