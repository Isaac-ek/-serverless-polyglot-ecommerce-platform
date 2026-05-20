#!/usr/bin/env bash
set -euo pipefail

API_URL="${API_URL:?API_URL is required}"

echo "Checking public product endpoint..."
curl -fsS "${API_URL}/products" >/dev/null

echo "Checking login URL endpoint..."
curl -fsS "${API_URL}/users/login-url" >/dev/null

echo "Smoke test completed successfully."

