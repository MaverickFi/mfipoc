mfipoc - Proof of Concept MaverickFi Deposit-X Model.

# ESHO ABM

## Local Development Setup

1. Install Poetry (if not already installed)
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

2. Clone the repository
```bash
git clone <repository-url>
cd esho-abm
```

3. Install dependencies
```bash
poetry install
```

4. Create local environment file
```bash
cp .env.example .env
```

5. Activate the virtual environment
```bash
poetry shell
```

6. Run the application
```bash
poetry run python -m esho_abm
```

## Deployment
The application is automatically deployed to AKS when changes are pushed to main.
See `.github/workflows/ci.yml` for the deployment process.