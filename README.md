## EcoTradeHub – Blockchain-Based Energy Trading Platform

This repository contains **EcoTradeHub**, a Django + Ethereum (Ganache) based platform for peer‑to‑peer renewable energy trading.

The app lets users:
- Register and log in as energy producers/consumers
- View a dashboard with energy + ETH balances
- List energy for sale and buy energy from others
- View blockchain‑backed trade history and a simple blockchain explorer

---

### 1. Tech Stack

- **Backend**: Django (Python)
- **Blockchain**: Ethereum smart contract (`EnergyTrading.sol`)  
  - Local blockchain: **Ganache**
  - Integration via **Web3.py**
- **Database**: SQLite (default) – can be swapped for PostgreSQL
- **Frontend**: Django templates + Bootstrap 5

---

### 2. Prerequisites

Before running the project locally, install:

- Python 3.11 (or compatible 3.x)
- Node.js (for Ganache UI if you use the desktop app)
- Ganache:
  - Either the **Ganache UI** desktop app, or
  - `ganache-cli` via npm

Optional (for development):
- Git
- VS Code / PyCharm

---

### 3. Quick Start – How to Run Locally

From a terminal:

```bash
git clone <your-repo-url>
cd energy-trading-platform

python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

pip install -r requirements.txt  # if present, or pip install django web3
python manage.py migrate
```

Now make sure Ganache is running:

- Start Ganache on `http://127.0.0.1:7545`
- Use the default workspace or the one configured for this project

Then run the Django server:

```bash
python manage.py runserver
```

Open the app in your browser:

- `http://127.0.0.1:8000/`

---

### 4. Blockchain Configuration

Key settings live in `energy_trading/settings.py`:

- `GANACHE_URL = "http://127.0.0.1:7545"`
- `CONTRACT_ADDRESS = "<deployed-contract-address>"`

If you redeploy the `EnergyTrading.sol` contract using Truffle or a custom script, update `CONTRACT_ADDRESS` to match the new deployment.

The integration helpers live in:

- `blockchain_utils/blockchain_service.py`
- `truffle-project/contracts/EnergyTrading.sol`

---

### 5. Running Migrations / Admin

Create a superuser (optional, for Django admin):

```bash
python manage.py createsuperuser
```

Then visit:

- `http://127.0.0.1:8000/admin/`

---

### 6. Notes for Instructors / Reviewers

- This project is designed as an **educational demo** of blockchain‑backed energy trading.
- Ganache is used as a **local test blockchain**; the system is not connected to mainnet.
- For a real deployment, you would:
  - Deploy the contract to a public testnet (e.g., Sepolia)
  - Replace `GANACHE_URL` with an HTTPS RPC endpoint (Infura/Alchemy/etc.)
  - Deploy Django to a cloud host (Railway/Render/Heroku/PythonAnywhere).

---

### 7. How to Push This Repo to GitHub

From inside the project folder:

```bash
git init
git add .
git commit -m "Initial commit – EcoTradeHub energy trading platform"
```

Create an empty repo on GitHub (no README, no .gitignore), then run:

```bash
git remote add origin https://github.com/<your-username>/<your-repo-name>.git
git branch -M main
git push -u origin main
```

After this, your complete project will be on GitHub and can be cloned + run with the steps above.


