"""
Agent "Support/FAQ IA & Messages contextuels" - Script de fonctionnement
"""
import os
import json
from typing import Dict, List
from dataclasses import dataclass
from datetime import datetime
import logging
from google.genai import GoogleGenAI

@dataclass
class MessageData:
    id: str
    user_id: str
    type: str  # "faq", "advice", "alert", "notification"
    content: str
    timestamp: str
    priority: str = "normal"  # "low", "normal", "high", "critical"
    context: Dict = None

class AgentSupportFAQ:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.api_key = os.getenv("API_KEY")
        if not self.api_key:
            raise ValueError("API_KEY environment variable not set")
        
        self.ai = GoogleGenAI(api_key=self.api_key)
        
        # Simuler une base de données en mémoire pour les messages
        self.messages_db = {}
        
        # Base de connaissances locale
        self.knowledge_base = {
            "securite": [
                "Toujours porter votre casque lors des livraisons",
                "Évitez les quartiers à forte criminalité",
                "Signalez toute activité suspecte aux autorités"
            ],
            "prix": [
                "Fixez des prix compétitifs par rapport à la concurrence",
                "Proposez des tarifs différenciés selon la distance",
                "Considérez les promotions pour fidéliser les clients"
            ],
            "recrutement": [
                "Vérifiez les antécédents des candidats",
                "Assurez-vous qu'ils connaissent bien la ville",
                "Mettez en place un contrat clair"
            ],
            "gestion_client": [
                "Soyez courtois et professionnel avec les clients",
                "Respectez les délais de livraison",
                "Demandez des feedbacks pour améliorer le service"
            ],
            "adaptation_locale": [
                "Utilisez les idiomes locaux pour vous connecter avec les clients",
                "Adaptez vos horaires aux routines locales",
                "Respectez les coutumes et traditions locales"
            ]
        }
        
    def respond_to_question(self, user_id: str, question: str, user_context: Dict = None) -> Dict:
        """Répond aux questions fréquentes"""
        self.logger.info(f"Réponse à la question pour l'utilisateur {user_id}")
        
        # Chercher dans la base de connaissances
        response = self._search_knowledge_base(question)
        
        if not response:
            # Utiliser l'IA si la réponse n'est pas trouvée dans la base
            response = self._generate_ai_response(user_id, question, user_context)
            
        # Créer un message
        message_id = self._create_message(user_id, "faq", response, "normal", user_context)
        
        return {
            "status": "success",
            "message_id": message_id,
            "response": response
        }
        
    def _search_knowledge_base(self, question: str) -> str:
        """Recherche dans la base de connaissances"""
        question_lower = question.lower()
        
        # Chercher des mots-clés dans la question
        for category, responses in self.knowledge_base.items():
            for response in responses:
                if any(keyword in question_lower for keyword in [category]):
                    return response
                    
        return ""
        
    def _generate_ai_response(self, user_id: str, question: str, user_context: Dict = None) -> str:
        """Génère une réponse avec l'IA"""
        prompt = f"""
        Tu es un expert du business local en Afrique. Réponds à la question suivante :
        Question: {question}
        
        Contexte utilisateur: {json.dumps(user_context, ensure_ascii=False) if user_context else "Aucun contexte fourni"}
        
        Réponds de manière claire, concise et en français. Assure-toi que la réponse soit applicable au contexte local africain.
        """
        
        try:
            response = self.ai.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            return response.text
        except Exception as e:
            self.logger.error(f"Erreur lors de la génération de réponse IA: {str(e)}")
            return "Désolé, je n'ai pas pu générer une réponse à votre question pour le moment. Veuillez réessayer plus tard."
            
    def send_daily_advice(self, user_id: str, user_context: Dict) -> Dict:
        """Envoie un conseil quotidien"""
        self.logger.info(f"Envoi du conseil quotidien pour l'utilisateur {user_id}")
        
        # Générer un conseil basé sur le contexte de l'utilisateur
        advice = self._generate_daily_advice(user_context)
        
        # Créer un message
        message_id = self._create_message(user_id, "advice", advice, "normal", user_context)
        
        return {
            "status": "success",
            "message_id": message_id,
            "advice": advice
        }
        
    def _generate_daily_advice(self, user_context: Dict) -> str:
        """Génère un conseil quotidien"""
        prompt = f"""
        Tu es un coach business expert en entrepreneuriat local africain. 
        Génère un conseil quotidien personnalisé basé sur le contexte suivant :
        {json.dumps(user_context, ensure_ascii=False) if user_context else "Aucun contexte fourni"}
        
        Le conseil doit être court, actionnable et en français. Il doit aider l'utilisateur à améliorer son business de livraison.
        """
        
        try:
            response = self.ai.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            return response.text
        except Exception as e:
            self.logger.error(f"Erreur lors de la génération de conseil quotidien: {str(e)}")
            return "Aujourd'hui, concentrez-vous sur la qualité de votre service. La satisfaction client est la clé de la fidélisation."
            
    def generate_alerts(self, user_id: str, alerts_context: Dict) -> Dict:
        """Génère des alertes marché/sécurité/opportunités"""
        self.logger.info(f"Génération d'alertes pour l'utilisateur {user_id}")
        
        alerts = []
        
        # Vérifier les alertes de sécurité
        security_alerts = self._generate_security_alerts(alerts_context)
        alerts.extend(security_alerts)
        
        # Vérifier les alertes de marché
        market_alerts = self._generate_market_alerts(alerts_context)
        alerts.extend(market_alerts)
        
        # Vérifier les opportunités
        opportunity_alerts = self._generate_opportunity_alerts(alerts_context)
        alerts.extend(opportunity_alerts)
        
        # Créer des messages pour chaque alerte
        message_ids = []
        for alert in alerts:
            message_id = self._create_message(
                user_id, 
                "alert", 
                alert["content"], 
                alert["priority"], 
                alerts_context
            )
            message_ids.append(message_id)
            
        return {
            "status": "success",
            "message_ids": message_ids,
            "alerts": alerts
        }
        
    def _generate_security_alerts(self, context: Dict) -> List[Dict]:
        """Génère des alertes de sécurité"""
        alerts = []
        
        # Exemple d'alerte de sécurité basée sur le contexte
        if context.get("ville") == "Abidjan" and context.get("quartiers", "").find("Plateau") != -1:
            alerts.append({
                "content": "Attention aux embouteillages fréquents au Plateau entre 17h et 19h. Planifiez vos livraisons en conséquence.",
                "priority": "normal"
            })
            
        return alerts
        
    def _generate_market_alerts(self, context: Dict) -> List[Dict]:
        """Génère des alertes de marché"""
        alerts = []
        
        # Exemple d'alerte de marché
        if context.get("capital") and int(context.get("capital", 0)) < 50000:
            alerts.append({
                "content": "Votre capital de départ est inférieur à 50 000 FCFA. Envisagez de commencer avec des livraisons à pied pour réduire les coûts initiaux.",
                "priority": "high"
            })
            
        return alerts
        
    def _generate_opportunity_alerts(self, context: Dict) -> List[Dict]:
        """Génère des alertes d'opportunités"""
        alerts = []
        
        # Exemple d'opportunité
        if context.get("transport") == "vélo":
            alerts.append({
                "content": "Avec un vélo, vous pouvez accéder à des zones difficiles d'accès pour les motos. Cela vous donne un avantage dans les quartiers denses.",
                "priority": "normal"
            })
            
        return alerts
        
    def send_contextual_notifications(self, user_id: str, notification_data: Dict) -> Dict:
        """Envoie des notifications contextuelles"""
        self.logger.info(f"Envoi de notifications contextuelles pour l'utilisateur {user_id}")
        
        # Créer une notification
        message_id = self._create_message(
            user_id, 
            "notification", 
            notification_data.get("content", ""), 
            notification_data.get("priority", "normal"), 
            notification_data
        )
        
        return {
            "status": "success",
            "message_id": message_id,
            "notification": notification_data
        }
        
    def _create_message(self, user_id: str, message_type: str, content: str, 
                       priority: str, context: Dict = None) -> str:
        """Crée un message dans la base de données"""
        import uuid
        
        message_id = str(uuid.uuid4())
        
        message = MessageData(
            id=message_id,
            user_id=user_id,
            type=message_type,
            content=content,
            timestamp=datetime.now().isoformat(),
            priority=priority,
            context=context
        )
        
        self.messages_db[message_id] = message
        
        return message_id
        
    def get_user_messages(self, user_id: str, message_types: List[str] = None, 
                         limit: int = 50, offset: int = 0) -> Dict:
        """Récupère les messages d'un utilisateur"""
        self.logger.info(f"Récupération des messages pour l'utilisateur {user_id}")
        
        # Filtrer les messages par utilisateur et type
        user_messages = []
        for message in self.messages_db.values():
            if message.user_id == user_id:
                if message_types is None or message.type in message_types:
                    user_messages.append(message)
                    
        # Trier par date (les plus récents en premier)
        user_messages.sort(key=lambda x: x.timestamp, reverse=True)
        
        # Appliquer la pagination
        total_count = len(user_messages)
        paginated_messages = user_messages[offset:offset + limit]
        
        # Convertir en format JSON
        messages_list = []
        for message in paginated_messages:
            messages_list.append({
                "id": message.id,
                "type": message.type,
                "content": message.content,
                "timestamp": message.timestamp,
                "priority": message.priority,
                "context": message.context
            })
            
        return {
            "status": "success",
            "messages": messages_list,
            "total_count": total_count,
            "limit": limit,
            "offset": offset
        }
        
    def get_faq_list(self) -> List[Dict]:
        """Récupère la liste des questions fréquentes"""
        self.logger.info("Récupération de la liste des FAQ")
        
        faq_list = []
        
        # Ajouter des questions fréquentes basées sur la base de connaissances
        for category, responses in self.knowledge_base.items():
            for response in responses:
                faq_list.append({
                    "category": category,
                    "question": f"Comment puis-je {category}?",
                    "answer": response
                })
                
        return faq_list
        
    def run(self) -> Dict:
        """Exécute les tâches de base de l'agent"""
        self.logger.info("Démarrage de l'Agent Support/FAQ IA & Messages contextuels...")
        
        # Vérifier l'état du système
        message_count = len(self.messages_db)
        
        return {
            "status": "running",
            "message": "Agent Support/FAQ IA & Messages contextuels opérationnel",
            "message_count": message_count,
            "features": [
                "Réponses aux questions fréquentes",
                "Conseils quotidiens personnalisés",
                "Alertes de sécurité/marché/opportunités",
                "Notifications contextuelles",
                "Base de connaissances locale",
                "Messages IA adaptatifs"
            ]
        }

# Point d'entrée pour l'exécution de l'agent
if __name__ == "__main__":
    # Exemple d'utilisation
    agent = AgentSupportFAQ()
    
    # Répondre à une question
    question_result = agent.respond_to_question(
        user_id="user123",
        question="Comment fixer des prix compétitifs?",
        user_context={
            "ville": "Abidjan",
            "transport": "vélo",
            "capital": "30000"
        }
    )
    print("Réponse à la question:", json.dumps(question_result, indent=2, ensure_ascii=False))
    
    # Envoyer un conseil quotidien
    advice_result = agent.send_daily_advice(
        user_id="user123",
        user_context={
            "ville": "Abidjan",
            "transport": "vélo",
            "capital": "30000"
        }
    )
    print("Conseil quotidien:", json.dumps(advice_result, indent=2, ensure_ascii=False))
    
    # Générer des alertes
    alert_result = agent.generate_alerts(
        user_id="user123",
        alerts_context={
            "ville": "Abidjan",
            "quartiers": "Plateau, Cocody",
            "transport": "vélo",
            "capital": "30000"
        }
    )
    print("Alertes:", json.dumps(alert_result, indent=2, ensure_ascii=False))
    
    # Lister les messages
    messages_result = agent.get_user_messages("user123")
    print("Messages:", json.dumps(messages_result, indent=2, ensure_ascii=False))
    
    # Exécuter l'agent
    run_result = agent.run()
    print("État de l'agent:", json.dumps(run_result, indent=2, ensure_ascii=False))