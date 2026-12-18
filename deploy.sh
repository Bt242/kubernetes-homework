#!/usr/bin/env bash
set -euo pipefail

RELEASE_NAME="pib323-app"
CHART_PATH="./helm/webapp"
NAMESPACE="pib323"

if ! command -v helm &> /dev/null; then
    echo "Hiba: A Helm nincs telepítve vagy nem található a PATH-ban."
    exit 1
fi

echo "Helm verzió: $(helm version --short)"
echo "Release telepítése/frissítése: $RELEASE_NAME (namespace: $NAMESPACE)..."

helm upgrade --install "$RELEASE_NAME" "$CHART_PATH" \
    --namespace "$NAMESPACE" \
    --create-namespace

echo ""
echo "Helm release státusza:"
helm status "$RELEASE_NAME" --namespace "$NAMESPACE"