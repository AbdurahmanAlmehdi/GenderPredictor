#!/bin/bash
# Test script for Gender Predictor API

echo "========================================"
echo "Gender Predictor API - Test Script"
echo "========================================"
echo ""

# Base URL
BASE_URL="http://localhost:8000"

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test health endpoint
echo -e "${YELLOW}1. Testing Health Endpoint${NC}"
curl -s "${BASE_URL}/health" | python3 -m json.tool
echo -e "${GREEN}✓ Health check complete${NC}\n"

# Test single prediction - Arabic name
echo -e "${YELLOW}2. Testing Single Prediction (Arabic)${NC}"
curl -s "${BASE_URL}/api/v1/predict-gender?name=محمد" | python3 -m json.tool
echo -e "${GREEN}✓ Arabic prediction complete${NC}\n"

# Test single prediction - English name
echo -e "${YELLOW}3. Testing Single Prediction (English)${NC}"
curl -s "${BASE_URL}/api/v1/predict-gender?name=Sarah" | python3 -m json.tool
echo -e "${GREEN}✓ English prediction complete${NC}\n"

# Test with threshold
echo -e "${YELLOW}4. Testing Prediction with Threshold${NC}"
curl -s "${BASE_URL}/api/v1/predict-gender?name=محمد&threshold=80" | python3 -m json.tool
echo -e "${GREEN}✓ Threshold prediction complete${NC}\n"

# Test batch prediction
echo -e "${YELLOW}5. Testing Batch Prediction${NC}"
curl -s -X POST "${BASE_URL}/api/v1/predict-gender/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "names": ["محمد", "Sarah", "Fatima", "John"],
    "threshold": 70
  }' | python3 -m json.tool
echo -e "${GREEN}✓ Batch prediction complete${NC}\n"

# Test statistics
echo -e "${YELLOW}6. Testing Statistics Endpoint${NC}"
curl -s "${BASE_URL}/api/v1/statistics" | python3 -m json.tool
echo -e "${GREEN}✓ Statistics retrieval complete${NC}\n"

echo "========================================"
echo -e "${GREEN}All tests completed!${NC}"
echo "========================================"

