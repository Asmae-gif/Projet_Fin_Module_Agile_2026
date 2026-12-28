"""
Script interactif de création d'utilisateur DeepIDS.
Aucun compte ni mot de passe par défaut dans le dépôt.
"""
from __future__ import annotations

import argparse
import getpass
import os
import sys
from pathlib import Path

# Permet l'exécution depuis la racine du projet.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

from backend import auth as auth_service
from backend import history_db


def validate_password(password: str) -> tuple[bool, str]:
    if len(password) < 12:
        return False, "Le mot de passe doit contenir au moins 12 caractères."
    return True, ""


def main():
    parser = argparse.ArgumentParser(description="Créer un utilisateur DeepIDS")
    parser.add_argument("--username", help="Nom d'utilisateur")
    parser.add_argument("--admin", action="store_true", help="Créer un compte administrateur")
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    history_db.init_db()

    username = (args.username or input("Nom d'utilisateur : ")).strip()
    if not username:
        print("Nom d'utilisateur invalide.", file=sys.stderr)
        sys.exit(2)

    existing = history_db.get_user_by_username(username)
    if existing:
        print("Cet utilisateur existe déjà.", file=sys.stderr)
        sys.exit(1)

    password = getpass.getpass("Mot de passe (12 caractères min.) : ")
    ok, msg = validate_password(password)
    if not ok:
        print(msg, file=sys.stderr)
        sys.exit(2)
    confirm = getpass.getpass("Confirmer le mot de passe : ")
    if password != confirm:
        print("Les mots de passe ne correspondent pas.", file=sys.stderr)
        sys.exit(2)

    password_hash = auth_service.hash_password(password)
    user_id = history_db.create_user(username, password_hash, is_admin=args.admin)
    role = "admin" if args.admin else "utilisateur"
    print(f"Utilisateur créé (id={user_id}, nom={username}, rôle={role}).")


if __name__ == "__main__":
    main()
