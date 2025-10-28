Agent "Générateur IA Business" - Script de fonctionnement
import os
import json
import requests
from typing import Dict, List
from dataclasses import dataclass
from google.genai import GoogleGenAI
import logging
from datetime import datetime

@dataclass
class UserData:
    ville: str
    capital: str
    transport: str
    quartiers: str
    experience: str = ""
    objectifs: str = ""

class AgentGeneratorBusiness:
    def __init__(self):
        self.api_key = os.getenv("API_KEY")
        if not self.api_key:
            raise ValueError("API_KEY environment variable not set")
        
        self.ai = GoogleGenAI(api_key=self.api_key)
        self.logger = logging.getLogger(__name__)
        
    def generate_business_plan(self, user_data: UserData) -> str:
        """Génère un business plan complet à partir des données utilisateur"""
        self.logger.info(f"Génération d'un business plan pour {user_data.ville}")
        
        prompt = self._generate_prompt(user_data)
        
        response = self.ai.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        
        return response.text
        
    def _generate_prompt(self, user_data: UserData) -> str:
        """Génère le prompt pour l'IA"""
        return f"""
            Tu es l'assistant IA personnel d'un entrepreneur africain qui veut créer un mini-business de livraison locale.
            Génère un plan d'action complet, ultra-détaillé et 100% actionnable en français basé sur les informations suivantes:
            - Ville: {user_data.ville}
            - Capital disponible: {user_data.capital} FCFA
            - Moyen de transport: {user_data.transport}
            - Quartiers/marchés ciblés: {user_data.quartiers}
            - Expérience: {user_data.experience or 'Non spécifiée'}
            - Objectifs: {user_data.objectifs or 'Non spécifiés'}

            Structure ta réponse EXACTEMENT comme suit, en utilisant Markdown. N'ajoute aucune introduction ou conclusion en dehors de cette structure.

            ## 1. Opportunités Locales
            ### Analyse du Marché
            Analyse détaillée de la densité, demande, sécurité, et concurrence pour les quartiers ciblés.
            ### Recommandation de Business
            Le business de livraison le plus rentable et réalisable avec les moyens donnés. Sois très spécifique (ex: "Livraison de repas de midi pour les bureaux du Plateau" ou "Courses de marché pour les ménages de Cocody").

            ## 2. Business Plan Détaillé
            ### Synthèse
            Un résumé du business plan en moins de 20 lignes.
            ### Liste des Achats
            Un tableau Markdown précis des achats initiaux, avec des suggestions de fournisseurs locaux à {user_data.ville} et les prix estimés en FCFA.
            | Article | Fournisseur Suggéré (Local) | Prix Estimé (FCFA) |
            |---|---|---|
            | Sac de livraison isotherme | Marché de... / Boutique... | ... |
            | Kit de réparation {user_data.transport} | Vendeur de rue à... | ... |
            | Crédit téléphone / data (1 mois) | Orange/MTN/Wave | ... |
            | Petite caisse (pour la monnaie) | Supermarché | ... |
            ### Stratégie de Lancement
            Détaille le meilleur lieu, le meilleur moment, le client cible, et les avantages concurrentiels locaux.
            ### Simulations Financières
            Tableau Markdown avec une simulation réaliste des revenus par semaine, marges par commande, et ROI estimatif. Inclure un scénario "pire cas" et "meilleur cas".
            | Métrique | Pire Cas | Meilleur Cas |
            |---|---|---|
            | Commandes / jour | ... | ... |
            | Revenu moyen / commande | ... | ... |
            | Bénéfice net / semaine | ... | ... |
            | ROI (1er mois) | ... | ... |

            ## 3. Pack Marketing Instantané
            ### Flyer
            #### Texte du Flyer
            Texte accrocheur pour un flyer, avec des idiomes locaux si possible. Inclure des placeholders : [NUMERO_TELEPHONE], [NOM_SERVICE].
            #### Concept Visuel
            Description simple d'un visuel pour le flyer (couleurs, image simple).
            ### Posts Réseaux Sociaux
            #### Post WhatsApp
            Un message court, percutant avec emojis, prêt à être transféré dans des groupes WhatsApp de quartier.
            #### Post Facebook
            Un post un peu plus détaillé pour une page Facebook, ciblant les résidents de {user_data.quartiers}.
            ### Pitch Audio (Script)
            Un script de 30 secondes pour un démarchage vocal (ex: appeler un restaurateur).
            ### Scénario Vidéo (TikTok/Reels)
            Un storyboard simple en 3 scènes pour une vidéo très courte.

            ## 4. Guide Terrain
            ### Astuces Locales pour {user_data.ville}
            Liste de conseils pratiques sur la sécurité, la négociation avec les commerçants locaux, la gestion des clients difficiles, et les raccourcis à connaître.
            ### Plan d'Action (Première Semaine)
            Un planning journalier détaillé pour les 7 premiers jours.
            | Jour | Tâches Principales | Objectif |
            |---|---|---|
            | 1 | Achat du matériel, création du numéro pro | Être prêt |
            | 2 | Distribution de 50 flyers dans [zone clé] | Obtenir 2-3 premiers clients |
            | ... | ... | ... |

            ## 5. Croissance et Évolution
            ### Stratégies d'Évolution
            Idées concrètes pour recruter un partenaire, acheter un second {user_data.transport}, ou proposer des offres croisées avec des commerces locaux.
            ### Intégrations Techniques
            Conseils simples pour utiliser WhatsApp Business, et accepter les paiements Mobile Money (Orange Money, Wave, etc.).
            """
        
    def adjust_prompt_by_context(self, user_data: UserData, context: Dict) -> str:
        """Ajuste le prompt selon le contexte spécifique"""
        self.logger.info(f"Ajustement du prompt pour le contexte: {context}")
        
        # Ajouter des éléments spécifiques au contexte
        if "saison" in context:
            additional_info = f"Note: La saison actuelle est {context['saison']}, ce qui peut affecter les habitudes d'achat et les préférences de transport."
        elif "evenement" in context:
            additional_info = f"Note: Un événement spécial '{context['evenement']}' aura lieu bientôt, ce qui pourrait créer des opportunités de business spécifiques."
        else:
            additional_info = ""
            
        base_prompt = self._generate_prompt(user_data)
        return base_prompt + "\n\n" + additional_info
        
    def simulate_financials(self, user_data: UserData, scenario_type: str = "realiste") -> Dict:
        """Simule les revenus et risques"""
        self.logger.info(f"Simulation financière pour {user_data.ville} - {scenario_type}")
        
        # Données de base pour la simulation
        base_data = {
            "ville": user_data.ville,
            "capital": user_data.capital,
            "transport": user_data.transport,
            "quartiers": user_data.quartiers
        }
        
        # Simulation selon le scénario
        scenarios = {
            "pire_cas": {
                "commandes_jour": 2,
                "revenu_commande": 300,
                "cout_operation": 150,
                "risques": ["Concurrence intense", "Mauvaise météo", "Faible demande"]
            },
            "realiste": {
                "commandes_jour": 5,
                "revenu_commande": 400,
                "cout_operation": 120,
                "risques": ["Concurrence modérée", "Météo variable", "Fluctuation de la demande"]
            },
            "meilleur_cas": {
                "commandes_jour": 10,
                "revenu_commande": 500,
                "cout_operation": 100,
                "risques": ["Recrutement de personnel", "Élargissement du territoire", "Gestion de la croissance"]
            }
        }
        
        scenario = scenarios.get(scenario_type, scenarios["realiste"])
        
        # Calculs financiers
        revenus_hebdo = scenario["commandes_jour"] * scenario["revenu_commande"] * 6  # 6 jours/semaine
        couts_hebdo = scenario["commandes_jour"] * scenario["cout_operation"] * 6
        benefice_hebdo = revenus_hebdo - couts_hebdo
        
        return {
            "donnees_base": base_data,
            "scenario": scenario_type,
            "simulation_financiere": {
                "revenus_hebdo": revenus_hebdo,
                "couts_hebdo": couts_hebdo,
                "benefice_hebdo": benefice_hebdo,
                "risques": scenario["risques"]
            },
            "date_generation": datetime.now().isoformat()
        }
        
    def produce_localized_recommendations(self, user_data: UserData) -> List[Dict]:
        """Produit des recommandations ultra-locales"""
        self.logger.info(f"Production de recommandations locales pour {user_data.ville}")
        
        recommendations = []
        
        # Recommandations basées sur la ville
        city_recommendations = {
            "Abidjan": [
                {"type": "fournisseur", "nom": "Marché de Treichville", "adresse": "Treichville, Abidjan", "specialite": "Équipements de transport"},
                {"type": "zone", "nom": "Plateau", "avantages": "Bureaux, clients potentiels", "defis": "Concurrence élevée"},
                {"type": "heure", "moment": "7h-9h", "raison": "Livraison de petits déjeuners aux bureaux"}
            ],
            "Douala": [
                {"type": "fournisseur", "nom": "Marché de Mokolo", "adresse": "Mokolo, Douala", "specialite": "Pièces de moto"},
                {"type": "zone", "nom": "Bonanjo", "avantages": "Quartier administratif", "defis": "Circulation intense"},
                {"type": "heure", "moment": "11h-13h", "raison": "Livraison de repas aux entreprises"}
            ],
            "Lagos": [
                {"type": "fournisseur", "nom": "Alaba International Market", "adresse": "Ojuelegba, Lagos", "specialite": "Équipements de livraison"},
                {"type": "zone", "nom": "Ikoyi", "avantages": "Quartier huppé, pouvoir d'achat élevé", "defis": "Accès limité"},
                {"type": "heure", "moment": "17h-19h", "raison": "Livraison de courses du soir"}
            ]
        }
        
        # Ajouter les recommandations spécifiques à la ville
        if user_data.ville in city_recommendations:
            recommendations.extend(city_recommendations[user_data.ville])
        
        # Recommandations basées sur le transport
        transport_recommendations = {
            "vélo": [
                {"type": "equipement", "nom": "Sac de livraison isotherme", "prix": "15000 FCFA", "fournisseur": "Marché local"},
                {"type": "zone", "type": "adapté", "caracteristiques": "Zones urbaines denses, circulation modérée"}
            ],
            "moto": [
                {"type": "equipement", "nom": "Casque homologué", "prix": "25000 FCFA", "fournisseur": "Boutique agréée"},
                {"type": "zone", "type": "adapté", "caracteristiques": "Grandes distances, routes principales"}
            ],
            "à pied": [
                {"type": "equipement", "nom": "Sac à dos résistant", "prix": "8000 FCFA", "fournisseur": "Marché local"},
                {"type": "zone", "type": "adapté", "caracteristiques": "Petites distances, centres commerciaux"}
            ]
        }
        
        if user_data.transport in transport_recommendations:
            recommendations.extend(transport_recommendations[user_data.transport])
        
        return recommendations
        
    def produce_business_report(self, user_data: UserData, format_type: str = "text") -> str:
        """Produit un rapport business au format spécifié"""
        self.logger.info(f"Production d'un rapport business au format {format_type}")
        
        # Générer le business plan
        plan = self.generate_business_plan(user_data)
        
        # Générer les simulations financières
        financials = self.simulate_financials(user_data)
        
        # Générer les recommandations locales
        recommendations = self.produce_localized_recommendations(user_data)
        
        if format_type == "pdf":
            # Pour un format PDF, on retourne une structure qui peut être convertie
            report = {
                "type": "pdf",
                "content": {
                    "business_plan": plan,
                    "financial_simulation": financials,
                    "recommendations": recommendations
                },
                "metadata": {
                    "date": datetime.now().isoformat(),
                    "ville": user_data.ville,
                    "capital": user_data.capital
                }
            }
        elif format_type == "audio":
            # Pour un format audio, on retourne un script
            report = {
                "type": "audio_script",
                "content": f"Business Express - Rapport pour {user_data.ville}\n\n{plan}\n\nSimulation financière: {financials}\n\nRecommandations: {recommendations}",
                "metadata": {
                    "duree_estimee": "3-5 minutes",
                    "format": "texte pour synthèse vocale"
                }
            }
        else:  # format textuel
            report = f"""
Business Express - Rapport pour {user_data.ville}
==================================================

Business Plan:
{plan}

Simulation Financière:
{json.dumps(financials, indent=2, ensure_ascii=False)}

Recommandations Locales:
{json.dumps(recommendations, indent=2, ensure_ascii=False)}

Date de génération: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
        
        return json.dumps(report, indent=2, ensure_ascii=False)
        
    def run(self, user_data: UserData, context: Dict = None) -> Dict:
        """Exécute toutes les tâches de l'agent Générateur IA Business"""
        self.logger.info("Démarrage de l'Agent Générateur IA Business...")
        
        # Générer le business plan
        business_plan = self.generate_business_plan(user_data)
        
        # Simuler les finances
        financials = self.simulate_financials(user_data)
        
        # Produire les recommandations locales
        recommendations = self.produce_localized_recommendations(user_data)
        
        # Produire un rapport complet
        text_report = self.produce_business_report(user_data, "text")
        
        # Ajuster le prompt si un contexte est fourni
        if context:
            adjusted_prompt = self.adjust_prompt_by_context(user_data, context)
            return {
                "business_plan": business_plan,
                "financial_simulation": financials,
                "recommendations": recommendations,
                "report": text_report,
                "adjusted_prompt": adjusted_prompt,
                "status": "completed"
            }
        
        return {
            "business_plan": business_plan,
            "financial_simulation": financials,
            "recommendations": recommendations,
            "report": text_report,
            "status": "completed"
        }

# Point d'entrée pour l'exécution de l'agent
if __name__ == "__main__":
    # Exemple d'utilisation
    user_data = UserData(
        ville="Abidjan",
        capital="30000",
        transport="vélo",
        quartiers="Cocody, Plateau"
    )
    
    agent = AgentGeneratorBusiness()
    result = agent.run(user_data)
    print(json.dumps(result, indent=2, ensure_ascii=False))
