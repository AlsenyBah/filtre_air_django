#!/usr/bin/env python3
"""
Script de démarrage HTTPS Django
"""
import os
import sys
import subprocess

def main():
    print("=" * 50)
    print(" DÉMARRAGE SERVEUR DJANGO HTTPS")
    print("=" * 50)
    
    # Vérifier si manage.py existe
    if not os.path.exists('manage.py'):
        print("ERREUR: manage.py non trouvé!")
        print("Placez ce script à la racine de votre projet Django")
        return
    
    # Vérifier si les certificats existent
    if not os.path.exists('ssl_cert/cert.pem') or not os.path.exists('ssl_cert/key.pem'):
        print("Création du dossier ssl_cert...")
        os.makedirs('ssl_cert', exist_ok=True)
        
        try:
            # Générer la clé privée
            print("Génération de la clé privée...")
            subprocess.run([
                'openssl', 'genrsa', '-out', 'ssl_cert/key.pem', '2048'
            ], check=True, capture_output=True)
            
            # Générer le certificat auto-signé
            print("Génération du certificat...")
            subprocess.run([
                'openssl', 'req', '-new', '-x509', '-key', 'ssl_cert/key.pem', 
                '-out', 'ssl_cert/cert.pem', '-days', '365',
                '-subj', '/C=FR/ST=Paris/L=Paris/O=FiltreAir/CN=192.168.20.181'
            ], check=True, capture_output=True)
            
            print("Certificats générés avec succès!")
            
        except subprocess.CalledProcessError as e:
            print(f"Erreur lors de la génération des certificats!")
            return
    
    # Démarrer le serveur HTTPS
    print("\nINFORMATIONS DE CONNEXION:")
    print("   URL: https://192.168.20.181:8443")
    print("   Port: 8443 (HTTPS)")
    print("\nDémarrage du serveur... (CTRL+C pour arrêter)")
    print("-" * 50)
    
    try:
        subprocess.run([
            'python', 'manage.py', 'runsslserver',
            '192.168.20.181:8443',
            '--certificate', 'ssl_cert/cert.pem', 
            '--key', 'ssl_cert/key.pem',
            '--noreload'
        ])
    except KeyboardInterrupt:
        print("\nServeur arrêté par l'utilisateur")
    except Exception as e:
        print(f"Erreur: {e}")

if __name__ == "__main__":
    main()