#!/bin/bash

# Update package lists
echo "Updating package lists..."
sudo apt-get update

# Install Python and pip
echo "Installing Python and pip..."
sudo apt-get install -y python3 python3-pip python3-venv

# Install PostgreSQL
echo "Installing PostgreSQL..."
sudo apt-get install -y postgresql postgresql-contrib

# Install build dependencies for psycopg2 and other packages
echo "Installing build dependencies..."
sudo apt-get install -y python3-dev libpq-dev build-essential

# Install Node.js and npm (for Playwright)
echo "Installing Node.js and npm..."
curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -
sudo apt-get install -y nodejs

# Create project directory in WSL home
WSL_PROJECT_DIR=~/ecommerce-data-engineering
mkdir -p $WSL_PROJECT_DIR

# Copy project files from Windows to WSL
echo "Copying project files to WSL..."
cp -r "/mnt/c/Users/derick.imbati/OneDrive - Aga Khan University/Documents/MasterPiece/Personal/E-commerce Data Engineer - Technical Test/"* "$WSL_PROJECT_DIR/"

# Navigate to project directory
cd $WSL_PROJECT_DIR

# Create and activate virtual environment
echo "Setting up Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Install Playwright browsers
echo "Installing Playwright browsers..."
python -m playwright install

# Initialize PostgreSQL
echo "Setting up PostgreSQL..."
sudo -u postgres psql -c "CREATE USER ecom_user WITH PASSWORD 'ecom_password';"
sudo -u postgres psql -c "CREATE DATABASE ecom_db OWNER ecom_user;"
sudo -u postgres psql -d ecom_db -c "GRANT ALL PRIVILEGES ON DATABASE ecom_db TO ecom_password;"

# Create .env file
echo "Creating .env file..."
cat > .env <<EOL
# Database
DB_NAME=ecom_db
DB_USER=ecom_user
DB_PASSWORD=ecom_password
DB_HOST=localhost
DB_PORT=5432

# Scrapy Settings
USER_AGENT=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36
ROBOTSTXT_OBEY=True
EOL

echo "Setup complete! To get started, run:"
echo "1. source venv/bin/activate"
echo "2. cd $WSL_PROJECT_DIR"
echo "3. scrapy startproject ecommerce_scraper"
