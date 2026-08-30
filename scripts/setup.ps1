# AEGIS Backend - Windows Setup Script
# Run from project root: .\scripts\setup.ps1

Write-Host "Creating virtual environment..."
python -m venv .venv

Write-Host "Activating virtual environment..."
.\.venv\Scripts\Activate.ps1

Write-Host "Upgrading pip..."
python -m pip install --upgrade pip

Write-Host "Installing dependencies..."
pip install -r requirements.txt

Write-Host "Setup complete! Run the server with:"
Write-Host "  uvicorn app.main:app --reload"
