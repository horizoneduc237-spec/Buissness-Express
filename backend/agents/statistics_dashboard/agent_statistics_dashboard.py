"""
Agent "Statistiques & Dashboard" - Script de fonctionnement
"""
import os
import json
from typing import Dict, List
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
import matplotlib.pyplot as plt
import io
import base64

@dataclass
class StatisticData:
    user_id: str
    metric: str
    value: float
    timestamp: str
    category: str = "general"

class AgentStatisticsDashboard:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Simuler une base de données en mémoire
        # Dans une implémentation réelle, cela serait une base de données
        self.statistics_db = {}
        
    def collect_statistic(self, user_id: str, metric: str, value: float, 
                         category: str = "general") -> Dict:
        """Collecte une statistique"""
        self.logger.info(f"Collection de la statistique {metric} pour l'utilisateur {user_id}")
        
        # Créer un identifiant unique pour la statistique
        stat_id = f"{user_id}_{metric}_{datetime.now().isoformat()}"
        
        statistic = StatisticData(
            user_id=user_id,
            metric=metric,
            value=value,
            timestamp=datetime.now().isoformat(),
            category=category
        )
        
        # Stocker la statistique
        self.statistics_db[stat_id] = statistic
        
        return {
            "status": "success",
            "message": "Statistique collectée avec succès",
            "statistic_id": stat_id
        }
        
    def get_user_statistics(self, user_id: str, category: str = None, 
                           days: int = 30) -> Dict:
        """Récupère les statistiques d'un utilisateur"""
        self.logger.info(f"Récupération des statistiques pour l'utilisateur {user_id}")
        
        # Calculer la date de référence
        reference_date = datetime.now() - timedelta(days=days)
        
        # Filtrer les statistiques par utilisateur et période
        user_stats = []
        for stat in self.statistics_db.values():
            if stat.user_id == user_id:
                stat_date = datetime.fromisoformat(stat.timestamp)
                if stat_date >= reference_date:
                    if category is None or stat.category == category:
                        user_stats.append(stat)
                        
        # Trier par date
        user_stats.sort(key=lambda x: x.timestamp)
        
        # Convertir en format JSON
        stats_list = []
        for stat in user_stats:
            stats_list.append({
                "metric": stat.metric,
                "value": stat.value,
                "timestamp": stat.timestamp,
                "category": stat.category
            })
            
        return {
            "status": "success",
            "statistics": stats_list,
            "count": len(stats_list),
            "period_days": days
        }
        
    def calculate_aggregates(self, user_id: str, metric: str, days: int = 30) -> Dict:
        """Calcule les agrégats pour une métrique"""
        self.logger.info(f"Calcul des agrégats pour {metric} de l'utilisateur {user_id}")
        
        # Calculer la date de référence
        reference_date = datetime.now() - timedelta(days=days)
        
        # Filtrer les statistiques
        values = []
        for stat in self.statistics_db.values():
            if (stat.user_id == user_id and 
                stat.metric == metric and 
                datetime.fromisoformat(stat.timestamp) >= reference_date):
                values.append(stat.value)
                
        if not values:
            return {
                "status": "success",
                "metric": metric,
                "aggregates": {
                    "count": 0,
                    "sum": 0,
                    "avg": 0,
                    "min": 0,
                    "max": 0
                }
            }
            
        aggregates = {
            "count": len(values),
            "sum": sum(values),
            "avg": sum(values) / len(values),
            "min": min(values),
            "max": max(values)
        }
        
        return {
            "status": "success",
            "metric": metric,
            "aggregates": aggregates
        }
        
    def generate_time_series_data(self, user_id: str, metric: str, 
                                 days: int = 30) -> Dict:
        """Génère des données de série temporelle"""
        self.logger.info(f"Génération de série temporelle pour {metric} de l'utilisateur {user_id}")
        
        # Calculer la date de référence
        reference_date = datetime.now() - timedelta(days=days)
        
        # Filtrer et trier les statistiques
        time_series = []
        for stat in self.statistics_db.values():
            if (stat.user_id == user_id and 
                stat.metric == metric and 
                datetime.fromisoformat(stat.timestamp) >= reference_date):
                time_series.append({
                    "timestamp": stat.timestamp,
                    "value": stat.value
                })
                
        # Trier par date
        time_series.sort(key=lambda x: x["timestamp"])
        
        return {
            "status": "success",
            "metric": metric,
            "time_series": time_series
        }
        
    def create_bar_chart(self, user_id: str, metric: str, days: int = 30) -> Dict:
        """Crée un graphique en barres"""
        self.logger.info(f"Création d'un graphique en barres pour {metric} de l'utilisateur {user_id}")
        
        # Obtenir les données de série temporelle
        time_series_data = self.generate_time_series_data(user_id, metric, days)
        
        if time_series_data["status"] != "success":
            return time_series_data
            
        time_series = time_series_data["time_series"]
        
        if not time_series:
            return {
                "status": "error",
                "message": "Aucune donnée disponible pour ce graphique"
            }
            
        # Extraire les dates et valeurs
        dates = [ts["timestamp"][:10] for ts in time_series]  # Juste la date
        values = [ts["value"] for ts in time_series]
        
        # Créer le graphique
        plt.figure(figsize=(10, 6))
        plt.bar(dates, values)
        plt.title(f"{metric} - {days} derniers jours")
        plt.xlabel("Date")
        plt.ylabel(metric)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        # Convertir en image base64
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png')
        img_buffer.seek(0)
        img_base64 = base64.b64encode(img_buffer.read()).decode('utf-8')
        plt.close()
        
        return {
            "status": "success",
            "chart_type": "bar",
            "metric": metric,
            "image_base64": img_base64,
            "data_points": len(time_series)
        }
        
    def create_line_chart(self, user_id: str, metric: str, days: int = 30) -> Dict:
        """Crée un graphique en ligne"""
        self.logger.info(f"Création d'un graphique en ligne pour {metric} de l'utilisateur {user_id}")
        
        # Obtenir les données de série temporelle
        time_series_data = self.generate_time_series_data(user_id, metric, days)
        
        if time_series_data["status"] != "success":
            return time_series_data
            
        time_series = time_series_data["time_series"]
        
        if not time_series:
            return {
                "status": "error",
                "message": "Aucune donnée disponible pour ce graphique"
            }
            
        # Extraire les dates et valeurs
        dates = [ts["timestamp"][:10] for ts in time_series]  # Juste la date
        values = [ts["value"] for ts in time_series]
        
        # Créer le graphique
        plt.figure(figsize=(10, 6))
        plt.plot(dates, values, marker='o')
        plt.title(f"{metric} - {days} derniers jours")
        plt.xlabel("Date")
        plt.ylabel(metric)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        # Convertir en image base64
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png')
        img_buffer.seek(0)
        img_base64 = base64.b64encode(img_buffer.read()).decode('utf-8')
        plt.close()
        
        return {
            "status": "success",
            "chart_type": "line",
            "metric": metric,
            "image_base64": img_base64,
            "data_points": len(time_series)
        }
        
    def generate_dashboard_data(self, user_id: str) -> Dict:
        """Génère les données pour le dashboard"""
        self.logger.info(f"Génération des données du dashboard pour l'utilisateur {user_id}")
        
        # Obtenir les statistiques de livraison de l'agent de gestion des livraisons
        # (Dans une implémentation réelle, cela serait via une API)
        delivery_stats = self._get_delivery_statistics(user_id)
        
        # Obtenir les statistiques générales
        general_stats = self._get_general_statistics(user_id)
        
        # Obtenir les alertes
        alerts = self._generate_alerts(user_id)
        
        # Obtenir les tendances
        trends = self._calculate_trends(user_id)
        
        return {
            "status": "success",
            "dashboard": {
                "delivery_statistics": delivery_stats,
                "general_statistics": general_stats,
                "alerts": alerts,
                "trends": trends,
                "last_updated": datetime.now().isoformat()
            }
        }
        
    def _get_delivery_statistics(self, user_id: str) -> Dict:
        """Obtient les statistiques de livraison (simulation)"""
        # Dans une implémentation réelle, cela viendrait de l'agent de gestion des livraisons
        return {
            "total_deliveries": 45,
            "total_revenue": 67500,
            "total_cost": 18000,
            "total_profit": 49500,
            "avg_revenue_per_delivery": 1500,
            "delivery_success_rate": 0.95
        }
        
    def _get_general_statistics(self, user_id: str) -> Dict:
        """Obtient les statistiques générales"""
        # Calculer quelques métriques basiques
        total_stats = len([s for s in self.statistics_db.values() if s.user_id == user_id])
        
        # Obtenir les catégories
        categories = list(set(s.category for s in self.statistics_db.values() if s.user_id == user_id))
        
        return {
            "total_statistics_collected": total_stats,
            "categories_tracked": categories,
            "active_days": 15
        }
        
    def _generate_alerts(self, user_id: str) -> List[Dict]:
        """Génère des alertes"""
        alerts = []
        
        # Vérifier si l'utilisateur a des livraisons récentes
        recent_deliveries = len([s for s in self.statistics_db.values() 
                               if s.user_id == user_id and s.category == "delivery" 
                               and datetime.fromisoformat(s.timestamp) > datetime.now() - timedelta(days=1)])
        
        if recent_deliveries == 0:
            alerts.append({
                "type": "info",
                "message": "Aucune livraison enregistrée aujourd'hui",
                "priority": "low"
            })
            
        # Vérifier la tendance du profit
        profit_stats = [s for s in self.statistics_db.values() 
                       if s.user_id == user_id and s.metric == "daily_profit"]
        
        if len(profit_stats) >= 7:
            last_week_profits = [s.value for s in profit_stats[-7:]]
            avg_profit = sum(last_week_profits) / len(last_week_profits)
            
            if avg_profit < 1000:  # Seuil arbitraire
                alerts.append({
                    "type": "warning",
                    "message": "Votre profit moyen est inférieur à 1000 FCFA cette semaine",
                    "priority": "medium"
                })
                
        return alerts
        
    def _calculate_trends(self, user_id: str) -> Dict:
        """Calcule les tendances"""
        trends = {}
        
        # Tendance des livraisons
        delivery_count_stats = [s for s in self.statistics_db.values() 
                               if s.user_id == user_id and s.metric == "daily_delivery_count"]
        
        if len(delivery_count_stats) >= 7:
            last_week_counts = [s.value for s in delivery_count_stats[-7:]]
            if len(last_week_counts) >= 2:
                trend = "stable"
                if last_week_counts[-1] > last_week_counts[0] * 1.1:
                    trend = "increasing"
                elif last_week_counts[-1] < last_week_counts[0] * 0.9:
                    trend = "decreasing"
                    
                trends["delivery_count"] = {
                    "trend": trend,
                    "current": last_week_counts[-1],
                    "previous": last_week_counts[0]
                }
                
        return trends
        
    def generate_market_opportunities(self, user_id: str) -> Dict:
        """Génère des alertes d'opportunités de marché"""
        self.logger.info(f"Génération d'opportunités de marché pour l'utilisateur {user_id}")
        
        opportunities = []
        
        # Vérifier les zones sous-exploitées
        # (Dans une implémentation réelle, cela viendrait de l'agent de gestion des livraisons)
        opportunities.append({
            "type": "zone_opportunity",
            "title": "Nouvelle zone à explorer",
            "description": "Le quartier de Bingerville montre un potentiel de croissance pour les livraisons",
            "priority": "medium",
            "action": "Considérez d'étendre vos services à ce quartier"
        })
        
        # Vérifier les heures creuses
        opportunities.append({
            "type": "time_opportunity",
            "title": "Optimisation des heures",
            "description": "Les livraisons entre 14h-16h sont sous-exploitées",
            "priority": "low",
            "action": "Proposez des promotions pendant ces heures"
        })
        
        return {
            "status": "success",
            "opportunities": opportunities
        }
        
    def run(self) -> Dict:
        """Exécute les tâches de base de l'agent"""
        self.logger.info("Démarrage de l'Agent Statistiques & Dashboard...")
        
        # Vérifier l'état du système
        stat_count = len(self.statistics_db)
        
        return {
            "status": "running",
            "message": "Agent Statistiques & Dashboard opérationnel",
            "statistic_count": stat_count,
            "features": [
                "Collecte de statistiques",
                "Calcul d'agrégats",
                "Génération de graphiques",
                "Dashboard interactif",
                "Alertes d'opportunités",
                "Analyse de tendances"
            ]
        }

# Point d'entrée pour l'exécution de l'agent
if __name__ == "__main__":
    # Exemple d'utilisation
    agent = AgentStatisticsDashboard()
    
    # Collecter quelques statistiques
    stat1 = agent.collect_statistic(
        user_id="user123",
        metric="daily_delivery_count",
        value=5,
        category="delivery"
    )
    print("Collection stat 1:", json.dumps(stat1, indent=2, ensure_ascii=False))
    
    stat2 = agent.collect_statistic(
        user_id="user123",
        metric="daily_revenue",
        value=7500,
        category="finance"
    )
    print("Collection stat 2:", json.dumps(stat2, indent=2, ensure_ascii=False))
    
    stat3 = agent.collect_statistic(
        user_id="user123",
        metric="daily_profit",
        value=4500,
        category="finance"
    )
    print("Collection stat 3:", json.dumps(stat3, indent=2, ensure_ascii=False))
    
    # Générer les données du dashboard
    dashboard_data = agent.generate_dashboard_data("user123")
    print("Données du dashboard:", json.dumps(dashboard_data, indent=2, ensure_ascii=False))
    
    # Créer un graphique
    chart_data = agent.create_line_chart("user123", "daily_profit", 7)
    print("Graphique:", json.dumps(chart_data, indent=2, ensure_ascii=False))
    
    # Exécuter l'agent
    run_result = agent.run()
    print("État de l'agent:", json.dumps(run_result, indent=2, ensure_ascii=False))