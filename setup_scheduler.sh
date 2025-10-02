#!/bin/bash

# Scheduler App Setup Script
# This script automates the installation and setup of the Scheduler App

set -e  # Exit on error

echo "=========================================="
echo "Scheduler App - Automated Setup"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if site name is provided
if [ -z "$1" ]; then
    echo -e "${RED}Error: Site name not provided${NC}"
    echo "Usage: ./setup_scheduler.sh [site-name]"
    echo "Example: ./setup_scheduler.sh mysite.local"
    exit 1
fi

SITE_NAME=$1
BENCH_PATH="/home/jerusalem/frappe-bench/frappe-benchh"

echo -e "${YELLOW}Site: ${SITE_NAME}${NC}"
echo -e "${YELLOW}Bench Path: ${BENCH_PATH}${NC}"
echo ""

# Step 1: Install Node dependencies
echo -e "${GREEN}[1/7] Installing Node dependencies...${NC}"
cd "${BENCH_PATH}/apps/scheduler_app/frontend"
if [ ! -d "node_modules" ]; then
    npm install
else
    echo "Node modules already installed, skipping..."
fi
echo ""

# Step 2: Build frontend
echo -e "${GREEN}[2/7] Building frontend...${NC}"
npm run build
echo ""

# Step 3: Install app on site
echo -e "${GREEN}[3/7] Installing app on site...${NC}"
cd "${BENCH_PATH}"
bench --site "${SITE_NAME}" install-app scheduler_app || echo "App already installed"
echo ""

# Step 4: Run migrations
echo -e "${GREEN}[4/7] Running database migrations...${NC}"
bench --site "${SITE_NAME}" migrate
echo ""

# Step 5: Clear cache
echo -e "${GREEN}[5/7] Clearing cache...${NC}"
bench --site "${SITE_NAME}" clear-cache
bench --site "${SITE_NAME}" clear-website-cache
echo ""

# Step 6: Create sample resources
echo -e "${GREEN}[6/7] Creating sample resources...${NC}"
bench --site "${SITE_NAME}" execute "scheduler_app.setup.create_sample_resources"
echo ""

# Step 7: Restart bench
echo -e "${GREEN}[7/7] Restarting bench...${NC}"
bench restart
echo ""

echo -e "${GREEN}=========================================="
echo "Setup Complete!"
echo "==========================================${NC}"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo "1. Access the scheduler at: http://${SITE_NAME}/scheduler"
echo "2. Create resources: Desk > Scheduler App > Resource"
echo "3. Start creating appointments!"
echo ""
echo -e "${YELLOW}Documentation:${NC}"
echo "See SETUP.md for detailed configuration and usage instructions"
echo ""
