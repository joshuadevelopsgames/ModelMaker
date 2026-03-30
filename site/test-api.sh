#!/bin/bash

# Simple test script for Model Maker API endpoints
# Usage: ./test-api.sh [base_url]
# Example: ./test-api.sh http://localhost:3000

BASE_URL="${1:-http://localhost:3000}"

echo "Testing Model Maker API against: $BASE_URL"
echo "========================================"
echo ""

# Test Health
echo "1. Testing GET /api/health"
curl -s "$BASE_URL/api/health" | jq . || echo "Failed"
echo ""

# Test Library
echo "2. Testing GET /api/library (first 2 items)"
curl -s "$BASE_URL/api/library" | jq '.[0:2]' || echo "Failed"
echo ""

# Test Plan (Free mode)
echo "3. Testing POST /api/plan (free mode)"
curl -s -X POST "$BASE_URL/api/plan" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "A dark evil mage with purple robes"}' | jq . || echo "Failed"
echo ""

# Test Plan (Constrained mode)
echo "4. Testing POST /api/plan (constrained mode with library_id)"
curl -s -X POST "$BASE_URL/api/plan" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Make it more ominous", "library_id": "zombie"}' | jq . || echo "Failed"
echo ""

# Test Generate
echo "5. Testing POST /api/generate"
curl -s -X POST "$BASE_URL/api/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "archetype": "zombie",
    "palette": "zombie",
    "entity_name": "dark_zombie"
  }' | jq . || echo "Failed"
echo ""

echo "========================================"
echo "Tests complete!"
