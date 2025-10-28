"""
Agent "Utilisateur & Authentification" - Script de fonctionnement
"""
import os
import json
import hashlib
import jwt
import uuid
from typing import Dict, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
from functools import wraps

@dataclass
class UserData:
    id: str
    name: str
    email: str
    password_hash: str
    ville: str
    capital: str
    transport: str
    quartiers: str
    role: str = "user"  # "user" ou "admin"
    created_at: str = None
    last_login: str = None

class AgentUserAuth:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.secret_key = os.getenv("JWT_SECRET_KEY", "default_secret_key")
        self.algorithm = "HS256"
        
        # Simuler une base de données en mémoire
        # Dans une implémentation réelle, cela serait une base de données
        self.users_db = {}
        self.sessions_db = {}
        
    def hash_password(self, password: str) -> str:
        """Hache un mot de passe avec SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
        
    def verify_password(self, password: str, hashed_password: str) -> bool:
        """Vérifie un mot de passe"""
        return self.hash_password(password) == hashed_password
        
    def generate_token(self, user_id: str, role: str) -> str:
        """Génère un token JWT"""
        payload = {
            "user_id": user_id,
            "role": role,
            "exp": datetime.utcnow() + timedelta(hours=24)  # Token valable 24h
        }
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        
    def verify_token(self, token: str) -> Optional[Dict]:
        """Vérifie un token JWT"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            self.logger.warning("Token expiré")
            return None
        except jwt.InvalidTokenError:
            self.logger.warning("Token invalide")
            return None
            
    def register_user(self, name: str, email: str, password: str, ville: str, 
                     capital: str, transport: str, quartiers: str) -> Dict:
        """Inscrit un nouvel utilisateur"""
        self.logger.info(f"Inscription de l'utilisateur {email}")
        
        # Vérifier si l'utilisateur existe déjà
        for user in self.users_db.values():
            if user.email == email:
                return {
                    "status": "error",
                    "message": "Un utilisateur avec cet email existe déjà"
                }
                
        # Créer l'utilisateur
        user_id = str(uuid.uuid4())
        password_hash = self.hash_password(password)
        
        user = UserData(
            id=user_id,
            name=name,
            email=email,
            password_hash=password_hash,
            ville=ville,
            capital=capital,
            transport=transport,
            quartiers=quartiers,
            role="user",
            created_at=datetime.now().isoformat()
        )
        
        # Stocker l'utilisateur
        self.users_db[user_id] = user
        
        # Générer un token
        token = self.generate_token(user_id, "user")
        
        return {
            "status": "success",
            "message": "Utilisateur inscrit avec succès",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "ville": user.ville,
                "capital": user.capital,
                "transport": user.transport,
                "quartiers": user.quartiers,
                "role": user.role
            },
            "token": token
        }
        
    def login_user(self, email: str, password: str) -> Dict:
        """Connecte un utilisateur"""
        self.logger.info(f"Connexion de l'utilisateur {email}")
        
        # Trouver l'utilisateur
        user = None
        for u in self.users_db.values():
            if u.email == email:
                user = u
                break
                
        if not user:
            return {
                "status": "error",
                "message": "Email ou mot de passe incorrect"
            }
            
        # Vérifier le mot de passe
        if not self.verify_password(password, user.password_hash):
            return {
                "status": "error",
                "message": "Email ou mot de passe incorrect"
            }
            
        # Mettre à jour la dernière connexion
        user.last_login = datetime.now().isoformat()
        
        # Générer un token
        token = self.generate_token(user.id, user.role)
        
        return {
            "status": "success",
            "message": "Connexion réussie",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "ville": user.ville,
                "capital": user.capital,
                "transport": user.transport,
                "quartiers": user.quartiers,
                "role": user.role,
                "last_login": user.last_login
            },
            "token": token
        }
        
    def logout_user(self, token: str) -> Dict:
        """Déconnecte un utilisateur"""
        self.logger.info("Déconnexion d'un utilisateur")
        
        # Vérifier le token
        payload = self.verify_token(token)
        if not payload:
            return {
                "status": "error",
                "message": "Token invalide"
            }
            
        # Supprimer la session (dans une implémentation réelle, on gérerait les sessions)
        # Ici, on considère que le token JWT est suffisant pour l'authentification
        
        return {
            "status": "success",
            "message": "Déconnexion réussie"
        }
        
    def get_user_profile(self, token: str) -> Dict:
        """Récupère le profil d'un utilisateur"""
        self.logger.info("Récupération du profil utilisateur")
        
        # Vérifier le token
        payload = self.verify_token(token)
        if not payload:
            return {
                "status": "error",
                "message": "Token invalide"
            }
            
        user_id = payload["user_id"]
        
        # Trouver l'utilisateur
        if user_id not in self.users_db:
            return {
                "status": "error",
                "message": "Utilisateur non trouvé"
            }
            
        user = self.users_db[user_id]
        
        return {
            "status": "success",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "ville": user.ville,
                "capital": user.capital,
                "transport": user.transport,
                "quartiers": user.quartiers,
                "role": user.role,
                "created_at": user.created_at,
                "last_login": user.last_login
            }
        }
        
    def update_user_profile(self, token: str, updates: Dict) -> Dict:
        """Met à jour le profil d'un utilisateur"""
        self.logger.info("Mise à jour du profil utilisateur")
        
        # Vérifier le token
        payload = self.verify_token(token)
        if not payload:
            return {
                "status": "error",
                "message": "Token invalide"
            }
            
        user_id = payload["user_id"]
        
        # Trouver l'utilisateur
        if user_id not in self.users_db:
            return {
                "status": "error",
                "message": "Utilisateur non trouvé"
            }
            
        user = self.users_db[user_id]
        
        # Mettre à jour les champs autorisés
        allowed_fields = ["name", "ville", "capital", "transport", "quartiers"]
        for field in allowed_fields:
            if field in updates:
                setattr(user, field, updates[field])
                
        return {
            "status": "success",
            "message": "Profil mis à jour avec succès",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "ville": user.ville,
                "capital": user.capital,
                "transport": user.transport,
                "quartiers": user.quartiers,
                "role": user.role
            }
        }
        
    def change_password(self, token: str, old_password: str, new_password: str) -> Dict:
        """Change le mot de passe d'un utilisateur"""
        self.logger.info("Changement de mot de passe")
        
        # Vérifier le token
        payload = self.verify_token(token)
        if not payload:
            return {
                "status": "error",
                "message": "Token invalide"
            }
            
        user_id = payload["user_id"]
        
        # Trouver l'utilisateur
        if user_id not in self.users_db:
            return {
                "status": "error",
                "message": "Utilisateur non trouvé"
            }
            
        user = self.users_db[user_id]
        
        # Vérifier l'ancien mot de passe
        if not self.verify_password(old_password, user.password_hash):
            return {
                "status": "error",
                "message": "Ancien mot de passe incorrect"
            }
            
        # Mettre à jour le mot de passe
        user.password_hash = self.hash_password(new_password)
        
        return {
            "status": "success",
            "message": "Mot de passe changé avec succès"
        }
        
    def delete_user(self, token: str) -> Dict:
        """Supprime un utilisateur"""
        self.logger.info("Suppression d'un utilisateur")
        
        # Vérifier le token
        payload = self.verify_token(token)
        if not payload:
            return {
                "status": "error",
                "message": "Token invalide"
            }
            
        user_id = payload["user_id"]
        
        # Vérifier que l'utilisateur existe
        if user_id not in self.users_db:
            return {
                "status": "error",
                "message": "Utilisateur non trouvé"
            }
            
        # Supprimer l'utilisateur
        del self.users_db[user_id]
        
        return {
            "status": "success",
            "message": "Utilisateur supprimé avec succès"
        }
        
    def get_all_users(self, token: str) -> Dict:
        """Récupère tous les utilisateurs (réservé aux admins)"""
        self.logger.info("Récupération de tous les utilisateurs")
        
        # Vérifier le token
        payload = self.verify_token(token)
        if not payload:
            return {
                "status": "error",
                "message": "Token invalide"
            }
            
        user_id = payload["user_id"]
        
        # Trouver l'utilisateur
        if user_id not in self.users_db:
            return {
                "status": "error",
                "message": "Utilisateur non trouvé"
            }
            
        user = self.users_db[user_id]
        
        # Vérifier les droits admin
        if user.role != "admin":
            return {
                "status": "error",
                "message": "Droits administrateur requis"
            }
            
        # Retourner tous les utilisateurs (sans les mots de passe)
        users_list = []
        for u in self.users_db.values():
            users_list.append({
                "id": u.id,
                "name": u.name,
                "email": u.email,
                "ville": u.ville,
                "capital": u.capital,
                "transport": u.transport,
                "quartiers": u.quartiers,
                "role": u.role,
                "created_at": u.created_at,
                "last_login": u.last_login
            })
            
        return {
            "status": "success",
            "users": users_list
        }
        
    def auth_middleware(self, token: str) -> Dict:
        """Middleware d'authentification"""
        payload = self.verify_token(token)
        if not payload:
            return {
                "status": "error",
                "message": "Token invalide",
                "authenticated": False
            }
            
        user_id = payload["user_id"]
        if user_id not in self.users_db:
            return {
                "status": "error",
                "message": "Utilisateur non trouvé",
                "authenticated": False
            }
            
        return {
            "status": "success",
            "authenticated": True,
            "user_id": user_id,
            "role": payload["role"]
        }
        
    def run(self) -> Dict:
        """Exécute les tâches de base de l'agent"""
        self.logger.info("Démarrage de l'Agent Utilisateur & Authentification...")
        
        # Vérifier l'état du système
        user_count = len(self.users_db)
        
        return {
            "status": "running",
            "message": "Agent Utilisateur & Authentification opérationnel",
            "user_count": user_count,
            "features": [
                "Inscription utilisateur",
                "Connexion/déconnexion",
                "Gestion de profil",
                "Authentification JWT",
                "Middleware de protection",
                "Gestion des rôles"
            ]
        }

# Point d'entrée pour l'exécution de l'agent
if __name__ == "__main__":
    # Exemple d'utilisation
    agent = AgentUserAuth()
    
    # Inscrire un utilisateur
    register_result = agent.register_user(
        name="Koffi Jean",
        email="koffi@example.com",
        password="motdepasse123",
        ville="Abidjan",
        capital="50000",
        transport="vélo",
        quartiers="Cocody, Plateau"
    )
    print("Inscription:", json.dumps(register_result, indent=2, ensure_ascii=False))
    
    # Connecter l'utilisateur
    if register_result["status"] == "success":
        token = register_result["token"]
        login_result = agent.login_user("koffi@example.com", "motdepasse123")
        print("Connexion:", json.dumps(login_result, indent=2, ensure_ascii=False))
        
        # Récupérer le profil
        profile_result = agent.get_user_profile(token)
        print("Profil:", json.dumps(profile_result, indent=2, ensure_ascii=False))
    
    # Exécuter l'agent
    run_result = agent.run()
    print("État de l'agent:", json.dumps(run_result, indent=2, ensure_ascii=False))