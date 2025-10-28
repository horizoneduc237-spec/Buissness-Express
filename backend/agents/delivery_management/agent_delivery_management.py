"""
Agent "Gestion des Livraisons" - Script de fonctionnement
"""
import os
import json
import uuid
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import logging

class DeliveryStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    ARCHIVED = "archived"

@dataclass
class DeliveryData:
    id: str
    user_id: str
    client: str
    revenue: float
    cost: float
    status: DeliveryStatus = DeliveryStatus.PENDING
    created_at: str = None
    updated_at: str = None
    delivered_at: str = None
    notes: str = ""

class AgentDeliveryManagement:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Simuler une base de données en mémoire
        # Dans une implémentation réelle, cela serait une base de données
        self.deliveries_db = {}
        
    def create_delivery(self, user_id: str, client: str, revenue: float, 
                       cost: float, notes: str = "") -> Dict:
        """Crée une nouvelle livraison"""
        self.logger.info(f"Création d'une livraison pour l'utilisateur {user_id}")
        
        # Créer la livraison
        delivery_id = str(uuid.uuid4())
        
        delivery = DeliveryData(
            id=delivery_id,
            user_id=user_id,
            client=client,
            revenue=revenue,
            cost=cost,
            status=DeliveryStatus.PENDING,
            created_at=datetime.now().isoformat(),
            notes=notes
        )
        
        # Stocker la livraison
        self.deliveries_db[delivery_id] = delivery
        
        return {
            "status": "success",
            "message": "Livraison créée avec succès",
            "delivery": {
                "id": delivery.id,
                "user_id": delivery.user_id,
                "client": delivery.client,
                "revenue": delivery.revenue,
                "cost": delivery.cost,
                "profit": delivery.revenue - delivery.cost,
                "status": delivery.status.value,
                "created_at": delivery.created_at,
                "notes": delivery.notes
            }
        }
        
    def get_delivery(self, delivery_id: str, user_id: str) -> Dict:
        """Récupère une livraison par son ID"""
        self.logger.info(f"Récupération de la livraison {delivery_id}")
        
        # Vérifier que la livraison existe
        if delivery_id not in self.deliveries_db:
            return {
                "status": "error",
                "message": "Livraison non trouvée"
            }
            
        delivery = self.deliveries_db[delivery_id]
        
        # Vérifier que l'utilisateur a le droit d'accéder à cette livraison
        if delivery.user_id != user_id:
            return {
                "status": "error",
                "message": "Accès refusé"
            }
            
        return {
            "status": "success",
            "delivery": {
                "id": delivery.id,
                "user_id": delivery.user_id,
                "client": delivery.client,
                "revenue": delivery.revenue,
                "cost": delivery.cost,
                "profit": delivery.revenue - delivery.cost,
                "status": delivery.status.value,
                "created_at": delivery.created_at,
                "updated_at": delivery.updated_at,
                "delivered_at": delivery.delivered_at,
                "notes": delivery.notes
            }
        }
        
    def update_delivery(self, delivery_id: str, user_id: str, updates: Dict) -> Dict:
        """Met à jour une livraison"""
        self.logger.info(f"Mise à jour de la livraison {delivery_id}")
        
        # Vérifier que la livraison existe
        if delivery_id not in self.deliveries_db:
            return {
                "status": "error",
                "message": "Livraison non trouvée"
            }
            
        delivery = self.deliveries_db[delivery_id]
        
        # Vérifier que l'utilisateur a le droit de modifier cette livraison
        if delivery.user_id != user_id:
            return {
                "status": "error",
                "message": "Accès refusé"
            }
            
        # Mettre à jour les champs autorisés
        allowed_fields = ["client", "revenue", "cost", "notes"]
        for field in allowed_fields:
            if field in updates:
                setattr(delivery, field, updates[field])
                
        # Mettre à jour le statut si fourni
        if "status" in updates:
            try:
                new_status = DeliveryStatus(updates["status"])
                old_status = delivery.status
                delivery.status = new_status
                delivery.updated_at = datetime.now().isoformat()
                
                # Si la livraison est marquée comme livrée, mettre à jour delivered_at
                if new_status == DeliveryStatus.DELIVERED and old_status != DeliveryStatus.DELIVERED:
                    delivery.delivered_at = datetime.now().isoformat()
            except ValueError:
                return {
                    "status": "error",
                    "message": "Statut invalide"
                }
                
        return {
            "status": "success",
            "message": "Livraison mise à jour avec succès",
            "delivery": {
                "id": delivery.id,
                "user_id": delivery.user_id,
                "client": delivery.client,
                "revenue": delivery.revenue,
                "cost": delivery.cost,
                "profit": delivery.revenue - delivery.cost,
                "status": delivery.status.value,
                "created_at": delivery.created_at,
                "updated_at": delivery.updated_at,
                "delivered_at": delivery.delivered_at,
                "notes": delivery.notes
            }
        }
        
    def delete_delivery(self, delivery_id: str, user_id: str) -> Dict:
        """Supprime une livraison"""
        self.logger.info(f"Suppression de la livraison {delivery_id}")
        
        # Vérifier que la livraison existe
        if delivery_id not in self.deliveries_db:
            return {
                "status": "error",
                "message": "Livraison non trouvée"
            }
            
        delivery = self.deliveries_db[delivery_id]
        
        # Vérifier que l'utilisateur a le droit de supprimer cette livraison
        if delivery.user_id != user_id:
            return {
                "status": "error",
                "message": "Accès refusé"
            }
            
        # Supprimer la livraison
        del self.deliveries_db[delivery_id]
        
        return {
            "status": "success",
            "message": "Livraison supprimée avec succès"
        }
        
    def list_deliveries(self, user_id: str, status: Optional[str] = None, 
                       limit: int = 50, offset: int = 0) -> Dict:
        """Liste les livraisons d'un utilisateur"""
        self.logger.info(f"Liste des livraisons pour l'utilisateur {user_id}")
        
        # Filtrer les livraisons par utilisateur
        user_deliveries = []
        for delivery in self.deliveries_db.values():
            if delivery.user_id == user_id:
                # Si un statut est spécifié, filtrer par statut
                if status is None or delivery.status.value == status:
                    user_deliveries.append(delivery)
                    
        # Trier par date de création (les plus récentes en premier)
        user_deliveries.sort(key=lambda x: x.created_at, reverse=True)
        
        # Appliquer la pagination
        total_count = len(user_deliveries)
        paginated_deliveries = user_deliveries[offset:offset + limit]
        
        # Convertir en format JSON
        deliveries_list = []
        for delivery in paginated_deliveries:
            deliveries_list.append({
                "id": delivery.id,
                "user_id": delivery.user_id,
                "client": delivery.client,
                "revenue": delivery.revenue,
                "cost": delivery.cost,
                "profit": delivery.revenue - delivery.cost,
                "status": delivery.status.value,
                "created_at": delivery.created_at,
                "updated_at": delivery.updated_at,
                "delivered_at": delivery.delivered_at,
                "notes": delivery.notes
            })
            
        return {
            "status": "success",
            "deliveries": deliveries_list,
            "total_count": total_count,
            "limit": limit,
            "offset": offset
        }
        
    def calculate_optimal_zones(self, user_id: str, deliveries: List[Dict]) -> Dict:
        """Calcule les zones optimales pour la livraison"""
        self.logger.info(f"Calcul des zones optimales pour l'utilisateur {user_id}")
        
        # Regrouper les livraisons par quartier
        zones = {}
        for delivery in deliveries:
            # Pour simplifier, on utilise les quartiers de l'utilisateur
            # Dans une implémentation réelle, on utiliserait les adresses de livraison
            user_quartiers = delivery.get("quartiers", "").split(",")
            for quartier in user_quartiers:
                quartier = quartier.strip()
                if quartier:
                    if quartier not in zones:
                        zones[quartier] = {
                            "count": 0,
                            "total_revenue": 0,
                            "total_cost": 0
                        }
                    zones[quartier]["count"] += 1
                    zones[quartier]["total_revenue"] += delivery.get("revenue", 0)
                    zones[quartier]["total_cost"] += delivery.get("cost", 0)
                    
        # Calculer les métriques pour chaque zone
        for zone_name, zone_data in zones.items():
            zone_data["profit"] = zone_data["total_revenue"] - zone_data["total_cost"]
            if zone_data["count"] > 0:
                zone_data["avg_revenue"] = zone_data["total_revenue"] / zone_data["count"]
                zone_data["avg_profit"] = zone_data["profit"] / zone_data["count"]
            else:
                zone_data["avg_revenue"] = 0
                zone_data["avg_profit"] = 0
                
        # Trier les zones par profit
        sorted_zones = sorted(zones.items(), key=lambda x: x[1]["profit"], reverse=True)
        
        return {
            "status": "success",
            "zones": dict(sorted_zones[:5]),  # Retourner les 5 meilleures zones
            "message": "Zones optimales calculées avec succès"
        }
        
    def get_delivery_statistics(self, user_id: str) -> Dict:
        """Récupère les statistiques de livraison pour un utilisateur"""
        self.logger.info(f"Récupération des statistiques pour l'utilisateur {user_id}")
        
        # Filtrer les livraisons par utilisateur
        user_deliveries = [d for d in self.deliveries_db.values() if d.user_id == user_id]
        
        if not user_deliveries:
            return {
                "status": "success",
                "statistics": {
                    "total_deliveries": 0,
                    "total_revenue": 0,
                    "total_cost": 0,
                    "total_profit": 0,
                    "avg_revenue": 0,
                    "avg_cost": 0,
                    "avg_profit": 0,
                    "delivery_success_rate": 0,
                    "top_clients": []
                }
            }
            
        # Calculer les statistiques
        total_deliveries = len(user_deliveries)
        total_revenue = sum(d.revenue for d in user_deliveries)
        total_cost = sum(d.cost for d in user_deliveries)
        total_profit = total_revenue - total_cost
        
        delivered_deliveries = [d for d in user_deliveries if d.status == DeliveryStatus.DELIVERED]
        delivery_success_rate = len(delivered_deliveries) / total_deliveries if total_deliveries > 0 else 0
        
        avg_revenue = total_revenue / total_deliveries if total_deliveries > 0 else 0
        avg_cost = total_cost / total_deliveries if total_deliveries > 0 else 0
        avg_profit = total_profit / total_deliveries if total_deliveries > 0 else 0
        
        # Trouver les meilleurs clients
        client_revenue = {}
        for delivery in user_deliveries:
            if delivery.client not in client_revenue:
                client_revenue[delivery.client] = 0
            client_revenue[delivery.client] += delivery.revenue
            
        top_clients = sorted(client_revenue.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            "status": "success",
            "statistics": {
                "total_deliveries": total_deliveries,
                "total_revenue": total_revenue,
                "total_cost": total_cost,
                "total_profit": total_profit,
                "avg_revenue": avg_revenue,
                "avg_cost": avg_cost,
                "avg_profit": avg_profit,
                "delivery_success_rate": delivery_success_rate,
                "top_clients": top_clients
            }
        }
        
    def archive_deliveries(self, user_id: str, older_than_days: int = 30) -> Dict:
        """Archive les livraisons anciennes"""
        self.logger.info(f"Archivage des livraisons pour l'utilisateur {user_id}")
        
        from datetime import timedelta
        
        # Calculer la date de référence
        reference_date = datetime.now() - timedelta(days=older_than_days)
        
        # Trouver les livraisons à archiver
        archived_count = 0
        for delivery in self.deliveries_db.values():
            if delivery.user_id == user_id:
                # Vérifier si la livraison est assez ancienne
                delivery_date = datetime.fromisoformat(delivery.created_at)
                if delivery_date < reference_date and delivery.status != DeliveryStatus.ARCHIVED:
                    delivery.status = DeliveryStatus.ARCHIVED
                    delivery.updated_at = datetime.now().isoformat()
                    archived_count += 1
                    
        return {
            "status": "success",
            "message": f"{archived_count} livraisons archivées",
            "archived_count": archived_count
        }
        
    def run(self) -> Dict:
        """Exécute les tâches de base de l'agent"""
        self.logger.info("Démarrage de l'Agent Gestion des Livraisons...")
        
        # Vérifier l'état du système
        delivery_count = len(self.deliveries_db)
        
        return {
            "status": "running",
            "message": "Agent Gestion des Livraisons opérationnel",
            "delivery_count": delivery_count,
            "features": [
                "Création de livraisons",
                "Mise à jour de livraisons",
                "Suivi des statuts",
                "Calcul des zones optimales",
                "Statistiques de livraison",
                "Archivage automatique"
            ]
        }

# Point d'entrée pour l'exécution de l'agent
if __name__ == "__main__":
    # Exemple d'utilisation
    agent = AgentDeliveryManagement()
    
    # Créer quelques livraisons
    delivery1 = agent.create_delivery(
        user_id="user123",
        client="Restaurant Le Bon goût",
        revenue=1500,
        cost=300,
        notes="Livraison de repas du midi"
    )
    print("Création livraison 1:", json.dumps(delivery1, indent=2, ensure_ascii=False))
    
    delivery2 = agent.create_delivery(
        user_id="user123",
        client="Supermarché Modern",
        revenue=2000,
        cost=400,
        notes="Courses hebdomadaires"
    )
    print("Création livraison 2:", json.dumps(delivery2, indent=2, ensure_ascii=False))
    
    # Mettre à jour une livraison
    if delivery1["status"] == "success":
        delivery_id = delivery1["delivery"]["id"]
        update_result = agent.update_delivery(
            delivery_id=delivery_id,
            user_id="user123",
            updates={"status": "delivered"}
        )
        print("Mise à jour livraison:", json.dumps(update_result, indent=2, ensure_ascii=False))
    
    # Lister les livraisons
    list_result = agent.list_deliveries(user_id="user123")
    print("Liste des livraisons:", json.dumps(list_result, indent=2, ensure_ascii=False))
    
    # Récupérer les statistiques
    stats_result = agent.get_delivery_statistics(user_id="user123")
    print("Statistiques:", json.dumps(stats_result, indent=2, ensure_ascii=False))
    
    # Exécuter l'agent
    run_result = agent.run()
    print("État de l'agent:", json.dumps(run_result, indent=2, ensure_ascii=False))