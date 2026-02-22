# 🍺 Beer Garden Shift Optimizer

A smart, AI-driven shift management and scheduling system built to solve the complex constraints of bar/restaurant staffing. 

## 🚀 Overview
This project transforms a standard scheduling problem into a mathematical optimization problem using Google's OR-Tools. It balances hard constraints (required staff per role), specific employee limitations (availability), and complex slot-based architectural rules (e.g., a bartender taking a double station vs. a waiter restricted to one slot).

## 🛠️ Technical Stack
* **Language:** Python
* **Optimization Engine:** Google OR-Tools (CP-SAT Solver)
* **Frontend:** Streamlit
* **Data Persistence:** JSON (Local File Storage)
* **Data Manipulation:** Pandas

## 🧠 Key Features & Algorithms
1. **CSP Solver (Constraint Satisfaction Problem):** Uses boolean decision variables and mathematical constraints to prune invalid scheduling branches and find optimal or feasible solutions instantly.
2. **Slot-Based Architecture:** * Differentiates between roles (Manager, Bartender, Waiter, Hostess).
   * Allows double-slotting for specific roles (e.g., a solo bartender covering two positions) while preventing overlaps for others.
3. **Dynamic Availability:** Reads from a persistent JSON database where employees submit their weekly availability via the UI, converting these into hard constraints (variable = 0) in the solver.
4. **Interactive UI:** Built with Streamlit for a seamless, mobile-friendly experience.

## 💻 How to Run Locally
1. Clone the repository.
2. Install dependencies: `pip install -r requirements.txt`
3. Run the Streamlit server: `streamlit run app.py`