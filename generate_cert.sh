#!/bin/bash

echo "GÉNÉRATION DES CERTIFICATS SSL"
echo "=================================="

# Créer le dossier ssl_cert
mkdir -p ssl_cert

echo "1. Génération de la clé privée (2048 bits)..."
openssl genrsa -out ssl_cert/key.pem 2048

echo "2. Génération du certificat auto-signé..."
openssl req -new -x509 -key ssl_cert/key.pem -out ssl_cert/cert.pem -days 365 -subj "/C=FR/ST=Paris/L=Paris/O=FiltreAir/CN=192.168.20.181"

echo ""
echo "CERTIFICATS GÉNÉRÉS AVEC SUCCÈS"
echo "Emplacement: ssl_cert/"
echo "Pour démarrer: python start_https.py"