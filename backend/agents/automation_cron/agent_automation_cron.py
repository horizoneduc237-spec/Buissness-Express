"""
Agent "Automatisation & Cron" - Script de fonctionnement
"""
import os
import json
from typing import Dict, List, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
import schedule
import time
import threading

@dataclass
class ScheduledTask:
    id: str
    name: str
    cron_expression: str
    function: Callable
    args: List = None
    kwargs: Dict = None
    last_run: str = None
    next_run: str = None
    enabled: bool = True

class AgentAutomationCron:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Simuler une base de données en mémoire pour les tâches
        self.tasks_db = {}
        
        # Simuler une base de données en mémoire pour les logs
        self.logs_db = []
        
        # Planificateur de tâches
        self.scheduler = schedule.Scheduler()
        
        # Démarrer le thread de planification
        self._start_scheduler_thread()
        
    def _start_scheduler_thread(self):
        """Démarre le thread de planification"""
        def run_scheduler():
            while True:
                self.scheduler.run_pending()
                time.sleep(1)
                
        scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        scheduler_thread.start()
        
    def schedule_asset_purge(self, older_than_days: int = 30) -> Dict:
        """Planifie la purge périodique d'assets"""
        self.logger.info(f"Planification de la purge d'assets de plus de {older_than_days} jours")
        
        # Créer une tâche pour purger les assets
        def purge_assets_task():
            # Dans une implémentation réelle, cela appellerait l'agent de stockage cloud
            self._log_task_execution("purge_assets", "Purge des assets expirés")
            return {"status": "success", "message": "Assets purgés"}
            
        task_id = self._create_scheduled_task(
            name="Purge des assets",
            cron_expression="0 2 * * *",  # Tous les jours à 2h du matin
            function=purge_assets_task
        )
        
        return {
            "status": "success",
            "message": "Tâche de purge d'assets planifiée",
            "task_id": task_id
        }
        
    def schedule_mailing_reminders(self) -> Dict:
        """Planifie les rappels par email"""
        self.logger.info("Planification des rappels par email")
        
        # Créer une tâche pour envoyer des rappels
        def send_reminders_task():
            # Dans une implémentation réelle, cela enverrait des emails
            self._log_task_execution("send_reminders", "Envoi des rappels par email")
            return {"status": "success", "message": "Rappels envoyés"}
            
        task_id = self._create_scheduled_task(
            name="Rappels par email",
            cron_expression="0 9 * * 1",  # Tous les lundis à 9h
            function=send_reminders_task
        )
        
        return {
            "status": "success",
            "message": "Tâche de rappels par email planifiée",
            "task_id": task_id
        }
        
    def schedule_promotional_offers(self) -> Dict:
        """Planifie la génération d'offres promotionnelles cycliques"""
        self.logger.info("Planification de la génération d'offres promotionnelles")
        
        # Créer une tâche pour générer des offres
        def generate_offers_task():
            # Dans une implémentation réelle, cela générerait des offres promotionnelles
            self._log_task_execution("generate_offers", "Génération d'offres promotionnelles")
            return {"status": "success", "message": "Offres générées"}
            
        task_id = self._create_scheduled_task(
            name="Génération d'offres",
            cron_expression="0 10 1 * *",  # Le 1er de chaque mois à 10h
            function=generate_offers_task
        )
        
        return {
            "status": "success",
            "message": "Tâche de génération d'offres planifiée",
            "task_id": task_id
        }
        
    def schedule_system_monitoring(self) -> Dict:
        """Planifie le monitoring du système"""
        self.logger.info("Planification du monitoring du système")
        
        # Créer une tâche pour surveiller le système
        def monitor_system_task():
            # Dans une implémentation réelle, cela surveillerait le système
            self._log_task_execution("monitor_system", "Monitoring du système")
            return {"status": "success", "message": "Système surveillé"}
            
        task_id = self._create_scheduled_task(
            name="Monitoring du système",
            cron_expression="*/30 * * * *",  # Toutes les 30 minutes
            function=monitor_system_task
        )
        
        return {
            "status": "success",
            "message": "Tâche de monitoring du système planifiée",
            "task_id": task_id
        }
        
    def schedule_push_notifications(self) -> Dict:
        """Planifie les notifications push planifiées"""
        self.logger.info("Planification des notifications push")
        
        # Créer une tâche pour envoyer des notifications
        def send_push_notifications_task():
            # Dans une implémentation réelle, cela enverrait des notifications push
            self._log_task_execution("send_push_notifications", "Envoi des notifications push")
            return {"status": "success", "message": "Notifications envoyées"}
            
        task_id = self._create_scheduled_task(
            name="Notifications push",
            cron_expression="0 8 * * *",  # Tous les jours à 8h du matin
            function=send_push_notifications_task
        )
        
        return {
            "status": "success",
            "message": "Tâche de notifications push planifiée",
            "task_id": task_id
        }
        
    def _create_scheduled_task(self, name: str, cron_expression: str, 
                              function: Callable, args: List = None, kwargs: Dict = None) -> str:
        """Crée une tâche planifiée"""
        import uuid
        
        task_id = str(uuid.uuid4())
        
        task = ScheduledTask(
            id=task_id,
            name=name,
            cron_expression=cron_expression,
            function=function,
            args=args or [],
            kwargs=kwargs or {},
            enabled=True
        )
        
        # Planifier la tâche avec le scheduler
        self._schedule_with_cron(task)
        
        # Stocker la tâche
        self.tasks_db[task_id] = task
        
        return task_id
        
    def _schedule_with_cron(self, task: ScheduledTask):
        """Planifie une tâche avec une expression cron"""
        # Convertir l'expression cron en planification
        parts = task.cron_expression.split()
        
        if len(parts) == 5:
            minute, hour, day, month, weekday = parts
            
            # Pour simplifier, on ne gère que quelques cas de base
            if minute != "*" and hour != "*" and day == "*" and month == "*" and weekday == "*":
                # Exécution quotidienne à une heure spécifique
                self.scheduler.every().day.at(f"{hour}:{minute}").do(
                    self._execute_task, task_id=task.id
                )
            elif minute == "0" and hour != "*" and day == "*" and month == "*" and weekday != "*":
                # Exécution hebdomadaire un jour spécifique
                days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
                if weekday.isdigit() and 0 <= int(weekday) <= 6:
                    day_name = days[int(weekday)]
                    getattr(self.scheduler.every(), day_name).at(f"{hour}:00").do(
                        self._execute_task, task_id=task.id
                    )
            elif minute == "0" and hour == "10" and day == "1" and month == "*" and weekday == "*":
                # Exécution mensuelle le 1er
                self.scheduler.every().month.do(
                    self._execute_task, task_id=task.id
                )
            elif minute == "*/30" and hour == "*" and day == "*" and month == "*" and weekday == "*":
                # Exécution toutes les 30 minutes
                self.scheduler.every(30).minutes.do(
                    self._execute_task, task_id=task.id
                )
                
    def _execute_task(self, task_id: str):
        """Exécute une tâche planifiée"""
        if task_id not in self.tasks_db:
            return
            
        task = self.tasks_db[task_id]
        
        if not task.enabled:
            return
            
        try:
            # Exécuter la fonction de la tâche
            result = task.function(*task.args, **task.kwargs)
            
            # Mettre à jour les informations de la tâche
            task.last_run = datetime.now().isoformat()
            
            # Logguer l'exécution
            self._log_task_execution(task_id, f"Tâche '{task.name}' exécutée avec succès", result)
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'exécution de la tâche {task_id}: {str(e)}")
            self._log_task_execution(task_id, f"Erreur lors de l'exécution de la tâche '{task.name}'", {"error": str(e)})
            
    def _log_task_execution(self, task_id: str, message: str, result: Dict = None):
        """Loggue l'exécution d'une tâche"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "task_id": task_id,
            "message": message,
            "result": result
        }
        
        self.logs_db.append(log_entry)
        
        # Limiter la taille des logs
        if len(self.logs_db) > 1000:
            self.logs_db = self.logs_db[-500:]
            
    def get_scheduled_tasks(self) -> Dict:
        """Récupère la liste des tâches planifiées"""
        self.logger.info("Récupération de la liste des tâches planifiées")
        
        tasks_list = []
        for task in self.tasks_db.values():
            tasks_list.append({
                "id": task.id,
                "name": task.name,
                "cron_expression": task.cron_expression,
                "last_run": task.last_run,
                "enabled": task.enabled
            })
            
        return {
            "status": "success",
            "tasks": tasks_list,
            "count": len(tasks_list)
        }
        
    def enable_task(self, task_id: str) -> Dict:
        """Active une tâche"""
        self.logger.info(f"Activation de la tâche {task_id}")
        
        if task_id not in self.tasks_db:
            return {
                "status": "error",
                "message": "Tâche non trouvée"
            }
            
        task = self.tasks_db[task_id]
        task.enabled = True
        
        return {
            "status": "success",
            "message": "Tâche activée"
        }
        
    def disable_task(self, task_id: str) -> Dict:
        """Désactive une tâche"""
        self.logger.info(f"Désactivation de la tâche {task_id}")
        
        if task_id not in self.tasks_db:
            return {
                "status": "error",
                "message": "Tâche non trouvée"
            }
            
        task = self.tasks_db[task_id]
        task.enabled = False
        
        return {
            "status": "success",
            "message": "Tâche désactivée"
        }
        
    def get_task_logs(self, task_id: str = None, limit: int = 50) -> Dict:
        """Récupère les logs des tâches"""
        self.logger.info("Récupération des logs des tâches")
        
        # Filtrer les logs par tâche si spécifié
        if task_id:
            task_logs = [log for log in self.logs_db if log["task_id"] == task_id]
        else:
            task_logs = self.logs_db
            
        # Trier par date (les plus récents en premier)
        task_logs.sort(key=lambda x: x["timestamp"], reverse=True)
        
        # Limiter le nombre de logs
        task_logs = task_logs[:limit]
        
        return {
            "status": "success",
            "logs": task_logs,
            "count": len(task_logs)
        }
        
    def run_custom_task(self, task_name: str, task_function: Callable, 
                       args: List = None, kwargs: Dict = None) -> Dict:
        """Exécute une tâche personnalisée"""
        self.logger.info(f"Exécution de la tâche personnalisée {task_name}")
        
        try:
            # Exécuter la fonction
            result = task_function(*args or [], **kwargs or {})
            
            # Logguer l'exécution
            self._log_task_execution("custom", f"Tâche personnalisée '{task_name}' exécutée", result)
            
            return {
                "status": "success",
                "message": f"Tâche personnalisée '{task_name}' exécutée avec succès",
                "result": result
            }
        except Exception as e:
            self.logger.error(f"Erreur lors de l'exécution de la tâche personnalisée {task_name}: {str(e)}")
            self._log_task_execution("custom", f"Erreur lors de la tâche personnalisée '{task_name}'", {"error": str(e)})
            
            return {
                "status": "error",
                "message": f"Erreur lors de l'exécution de la tâche personnalisée: {str(e)}"
            }
            
    def run(self) -> Dict:
        """Exécute les tâches de base de l'agent"""
        self.logger.info("Démarrage de l'Agent Automatisation & Cron...")
        
        # Vérifier l'état du système
        task_count = len(self.tasks_db)
        log_count = len(self.logs_db)
        
        return {
            "status": "running",
            "message": "Agent Automatisation & Cron opérationnel",
            "task_count": task_count,
            "log_count": log_count,
            "features": [
                "Planification de tâches cron",
                "Purge automatique d'assets",
                "Rappels par email",
                "Génération d'offres promotionnelles",
                "Monitoring du système",
                "Notifications push planifiées",
                "Logs d'exécution",
                "Gestion des tâches"
            ]
        }

# Point d'entrée pour l'exécution de l'agent
if __name__ == "__main__":
    # Exemple d'utilisation
    agent = AgentAutomationCron()
    
    # Planifier quelques tâches
    purge_result = agent.schedule_asset_purge(30)
    print("Planification purge:", json.dumps(purge_result, indent=2, ensure_ascii=False))
    
    reminders_result = agent.schedule_mailing_reminders()
    print("Planification rappels:", json.dumps(reminders_result, indent=2, ensure_ascii=False))
    
    offers_result = agent.schedule_promotional_offers()
    print("Planification offres:", json.dumps(offers_result, indent=2, ensure_ascii=False))
    
    monitoring_result = agent.schedule_system_monitoring()
    print("Planification monitoring:", json.dumps(monitoring_result, indent=2, ensure_ascii=False))
    
    notifications_result = agent.schedule_push_notifications()
    print("Planification notifications:", json.dumps(notifications_result, indent=2, ensure_ascii=False))
    
    # Lister les tâches planifiées
    tasks_result = agent.get_scheduled_tasks()
    print("Tâches planifiées:", json.dumps(tasks_result, indent=2, ensure_ascii=False))
    
    # Exécuter une tâche personnalisée
    def custom_task():
        return {"result": "Tâche personnalisée exécutée avec succès"}
        
    custom_result = agent.run_custom_task("Test personnalisé", custom_task)
    print("Tâche personnalisée:", json.dumps(custom_result, indent=2, ensure_ascii=False))
    
    # Exécuter l'agent
    run_result = agent.run()
    print("État de l'agent:", json.dumps(run_result, indent=2, ensure_ascii=False))
    
    # Attendre quelques secondes pour voir les tâches s'exécuter
    print("Agent en cours d'exécution... Appuyez sur Ctrl+C pour arrêter.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Arrêt de l'agent.")