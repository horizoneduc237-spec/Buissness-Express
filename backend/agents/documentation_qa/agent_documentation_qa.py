"""
Agent "Documentation & QA" - Script de fonctionnement
"""
import os
import json
from typing import Dict, List
from dataclasses import dataclass
from datetime import datetime
import logging
import subprocess
import unittest
from coverage import Coverage

@dataclass
class DocumentationData:
    id: str
    title: str
    content: str
    type: str  # "readme", "api_docs", "user_guide", "dev_guide", "changelog"
    created_at: str
    updated_at: str
    version: str

@dataclass
class TestResult:
    test_name: str
    status: str  # "passed", "failed", "skipped"
    duration: float
    error_message: str = None

class AgentDocumentationQA:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Simuler une base de données en mémoire pour la documentation
        self.docs_db = {}
        
        # Simuler une base de données en mémoire pour les résultats de tests
        self.tests_db = {}
        
        # Répertoires de documentation
        self.docs_dir = "documentation/"
        if not os.path.exists(self.docs_dir):
            os.makedirs(self.docs_dir)
            
    def generate_readme(self, project_info: Dict) -> Dict:
        """Génère le README.md du projet"""
        self.logger.info("Génération du README.md")
        
        readme_content = f"""# {project_info.get('name', 'Business Express')}
{project_info.get('description', 'Application de gestion de business express')}

## Description
{project_info.get('description', 'Application de gestion de business express')}

## Installation
1. Clonez le dépôt
2. Installez les dépendances : `npm install` ou `pip install -r requirements.txt`
3. Configurez les variables d'environnement
4. Lancez l'application

## Configuration
- API_KEY: Clé d'API pour l'IA
- JWT_SECRET_KEY: Clé secrète pour l'authentification
- DATABASE_URL: URL de la base de données

## Utilisation
Lancez l'application avec `npm start` ou `python app.py`

## Technologies
- Backend: Node.js/Python
- Frontend: React
- Base de données: PostgreSQL
- IA: Google Gemini

## Auteurs
{project_info.get('authors', 'Équipe Business Express')}

## License
{project_info.get('license', 'MIT')}
        """
        
        doc_id = self._create_documentation(
            "readme",
            "README.md",
            readme_content,
            "readme",
            "1.0.0"
        )
        
        return {
            "status": "success",
            "message": "README.md généré avec succès",
            "doc_id": doc_id
        }
        
    def generate_api_docs(self, endpoints: List[Dict]) -> Dict:
        """Génère la documentation API"""
        self.logger.info("Génération de la documentation API")
        
        api_docs_content = "# Documentation API\n\n"
        
        # Générer la documentation pour chaque endpoint
        for endpoint in endpoints:
            api_docs_content += f"## {endpoint.get('name', 'Endpoint')}\n"
            api_docs_content += f"### {endpoint.get('method', 'GET')} {endpoint.get('path', '/')}\n"
            api_docs_content += f"**Description:** {endpoint.get('description', 'Aucune description')}\n\n"
            
            # Paramètres
            if 'parameters' in endpoint:
                api_docs_content += "**Paramètres:**\n"
                api_docs_content += "| Nom | Type | Requis | Description |\n"
                api_docs_content += "|-----|------|---------|-------------|\n"
                for param in endpoint['parameters']:
                    api_docs_content += f"| {param.get('name', '')} | {param.get('type', '')} | {param.get('required', 'Non')} | {param.get('description', '')} |\n"
                api_docs_content += "\n"
                
            # Réponse
            if 'response' in endpoint:
                api_docs_content += "**Réponse:**\n"
                api_docs_content += "```json\n"
                api_docs_content += json.dumps(endpoint['response'], indent=2, ensure_ascii=False)
                api_docs_content += "\n```\n\n"
                
        doc_id = self._create_documentation(
            "api_docs",
            "API_DOCS.md",
            api_docs_content,
            "api_docs",
            "1.0.0"
        )
        
        return {
            "status": "success",
            "message": "Documentation API générée avec succès",
            "doc_id": doc_id
        }
        
    def generate_user_guide(self, features: List[Dict]) -> Dict:
        """Génère le guide utilisateur"""
        self.logger.info("Génération du guide utilisateur")
        
        user_guide_content = "# Guide Utilisateur\n\n"
        user_guide_content += "Bienvenue dans Business Express ! Ce guide vous aidera à utiliser l'application.\n\n"
        
        for feature in features:
            user_guide_content += f"## {feature.get('name', 'Fonctionnalité')}\n"
            user_guide_content += f"{feature.get('description', 'Description non fournie')}\n\n"
            user_guide_content += "**Comment utiliser:**\n"
            user_guide_content += f"{feature.get('instructions', 'Aucunes instructions fournies')}\n\n"
            
        doc_id = self._create_documentation(
            "user_guide",
            "USER_GUIDE.md",
            user_guide_content,
            "user_guide",
            "1.0.0"
        )
        
        return {
            "status": "success",
            "message": "Guide utilisateur généré avec succès",
            "doc_id": doc_id
        }
        
    def generate_dev_guide(self, architecture: Dict) -> Dict:
        """Génère le guide de développement"""
        self.logger.info("Génération du guide de développement")
        
        dev_guide_content = "# Guide de Développement\n\n"
        
        # Architecture
        dev_guide_content += "## Architecture\n"
        dev_guide_content += f"Le projet utilise une architecture {architecture.get('type', 'non spécifiée')}.\n\n"
        
        # Technologies
        dev_guide_content += "## Technologies\n"
        for tech in architecture.get('technologies', []):
            dev_guide_content += f"- {tech}\n"
        dev_guide_content += "\n"
        
        # Dépendances
        dev_guide_content += "## Dépendances\n"
        for dep in architecture.get('dependencies', []):
            dev_guide_content += f"- {dep}\n"
        dev_guide_content += "\n"
        
        # Structure du code
        dev_guide_content += "## Structure du Code\n"
        dev_guide_content += "```\n"
        for item in architecture.get('structure', []):
            dev_guide_content += f"{item}\n"
        dev_guide_content += "```\n\n"
        
        # Bonnes pratiques
        dev_guide_content += "## Bonnes Pratiques\n"
        for practice in architecture.get('best_practices', []):
            dev_guide_content += f"- {practice}\n"
        dev_guide_content += "\n"
        
        doc_id = self._create_documentation(
            "dev_guide",
            "DEV_GUIDE.md",
            dev_guide_content,
            "dev_guide",
            "1.0.0"
        )
        
        return {
            "status": "success",
            "message": "Guide de développement généré avec succès",
            "doc_id": doc_id
        }
        
    def _create_documentation(self, doc_type: str, filename: str, content: str, 
                             doc_category: str, version: str) -> str:
        """Crée un document de documentation"""
        import uuid
        
        doc_id = str(uuid.uuid4())
        
        doc = DocumentationData(
            id=doc_id,
            title=filename,
            content=content,
            type=doc_type,
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
            version=version
        )
        
        # Stocker la documentation
        self.docs_db[doc_id] = doc
        
        # Écrire le fichier
        file_path = os.path.join(self.docs_dir, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
            
        return doc_id
        
    def run_unit_tests(self, test_directory: str = "tests/") -> Dict:
        """Exécute les tests unitaires"""
        self.logger.info(f"Exécution des tests unitaires dans {test_directory}")
        
        try:
            # Utiliser unittest pour découvrir et exécuter les tests
            loader = unittest.TestLoader()
            suite = loader.discover(test_directory, pattern='test_*.py')
            
            # Exécuter les tests
            runner = unittest.TextTestRunner(verbosity=2)
            result = runner.run(suite)
            
            # Convertir les résultats
            test_results = []
            for test, error in result.errors:
                test_results.append(TestResult(
                    test_name=str(test),
                    status="failed",
                    duration=0,  # Impossible de déterminer la durée avec unittest.TextTestRunner
                    error_message=str(error)
                ))
                
            for test, failure in result.failures:
                test_results.append(TestResult(
                    test_name=str(test),
                    status="failed",
                    duration=0,
                    error_message=str(failure)
                ))
                
            for test in result.successes:
                test_results.append(TestResult(
                    test_name=str(test),
                    status="passed",
                    duration=0
                ))
                
            for test in result.skipped:
                test_results.append(TestResult(
                    test_name=str(test[0]),
                    status="skipped",
                    duration=0,
                    error_message=str(test[1])
                ))
                
            # Calculer les métriques
            total_tests = len(test_results)
            passed_tests = len([tr for tr in test_results if tr.status == "passed"])
            failed_tests = len([tr for tr in test_results if tr.status == "failed"])
            skipped_tests = len([tr for tr in test_results if tr.status == "skipped"])
            
            # Stocker les résultats
            test_run_id = str(datetime.now().timestamp())
            self.tests_db[test_run_id] = {
                "timestamp": datetime.now().isoformat(),
                "total_tests": total_tests,
                "passed": passed_tests,
                "failed": failed_tests,
                "skipped": skipped_tests,
                "results": [tr.__dict__ for tr in test_results]
            }
            
            return {
                "status": "success",
                "message": "Tests unitaires exécutés avec succès",
                "test_run_id": test_run_id,
                "metrics": {
                    "total": total_tests,
                    "passed": passed_tests,
                    "failed": failed_tests,
                    "skipped": skipped_tests,
                    "success_rate": (passed_tests / total_tests) * 100 if total_tests > 0 else 0
                }
            }
        except Exception as e:
            self.logger.error(f"Erreur lors de l'exécution des tests unitaires: {str(e)}")
            return {
                "status": "error",
                "message": f"Erreur lors de l'exécution des tests unitaires: {str(e)}"
            }
            
    def run_integration_tests(self, test_directory: str = "tests/integration/") -> Dict:
        """Exécute les tests d'intégration"""
        self.logger.info(f"Exécution des tests d'intégration dans {test_directory}")
        
        try:
            # Pour les tests d'intégration, nous allons utiliser subprocess
            # pour exécuter les tests avec un framework comme pytest
            result = subprocess.run(
                ["python", "-m", "pytest", test_directory, "-v"],
                capture_output=True,
                text=True
            )
            
            # Extraire les métriques des tests
            output = result.stdout
            total_tests = output.count("PASSED") + output.count("FAILED") + output.count("SKIPPED")
            passed_tests = output.count("PASSED")
            failed_tests = output.count("FAILED")
            skipped_tests = output.count("SKIPPED")
            
            # Stocker les résultats
            test_run_id = str(datetime.now().timestamp())
            self.tests_db[test_run_id] = {
                "timestamp": datetime.now().isoformat(),
                "type": "integration",
                "total_tests": total_tests,
                "passed": passed_tests,
                "failed": failed_tests,
                "skipped": skipped_tests,
                "output": output,
                "error_output": result.stderr
            }
            
            return {
                "status": "success",
                "message": "Tests d'intégration exécutés avec succès",
                "test_run_id": test_run_id,
                "metrics": {
                    "total": total_tests,
                    "passed": passed_tests,
                    "failed": failed_tests,
                    "skipped": skipped_tests,
                    "success_rate": (passed_tests / total_tests) * 100 if total_tests > 0 else 0
                }
            }
        except Exception as e:
            self.logger.error(f"Erreur lors de l'exécution des tests d'intégration: {str(e)}")
            return {
                "status": "error",
                "message": f"Erreur lors de l'exécution des tests d'intégration: {str(e)}"
            }
            
    def run_e2e_tests(self, test_directory: str = "tests/e2e/") -> Dict:
        """Exécute les tests de bout en bout"""
        self.logger.info(f"Exécution des tests de bout en bout dans {test_directory}")
        
        try:
            # Pour les tests e2e, nous allons utiliser subprocess
            # pour exécuter les tests avec un framework comme Cypress ou Selenium
            result = subprocess.run(
                ["python", "-m", "pytest", test_directory, "-v"],
                capture_output=True,
                text=True
            )
            
            # Extraire les métriques des tests
            output = result.stdout
            total_tests = output.count("PASSED") + output.count("FAILED") + output.count("SKIPPED")
            passed_tests = output.count("PASSED")
            failed_tests = output.count("FAILED")
            skipped_tests = output.count("SKIPPED")
            
            # Stocker les résultats
            test_run_id = str(datetime.now().timestamp())
            self.tests_db[test_run_id] = {
                "timestamp": datetime.now().isoformat(),
                "type": "e2e",
                "total_tests": total_tests,
                "passed": passed_tests,
                "failed": failed_tests,
                "skipped": skipped_tests,
                "output": output,
                "error_output": result.stderr
            }
            
            return {
                "status": "success",
                "message": "Tests de bout en bout exécutés avec succès",
                "test_run_id": test_run_id,
                "metrics": {
                    "total": total_tests,
                    "passed": passed_tests,
                    "failed": failed_tests,
                    "skipped": skipped_tests,
                    "success_rate": (passed_tests / total_tests) * 100 if total_tests > 0 else 0
                }
            }
        except Exception as e:
            self.logger.error(f"Erreur lors de l'exécution des tests de bout en bout: {str(e)}")
            return {
                "status": "error",
                "message": f"Erreur lors de l'exécution des tests de bout en bout: {str(e)}"
            }
            
    def generate_test_coverage(self, source_directory: str = "src/") -> Dict:
        """Génère la couverture de test"""
        self.logger.info(f"Génération de la couverture de test pour {source_directory}")
        
        try:
            # Utiliser coverage.py pour mesurer la couverture
            cov = Coverage(source=[source_directory])
            cov.start()
            
            # Exécuter les tests pour collecter la couverture
            # Pour cet exemple, nous allons juste exécuter unittest
            loader = unittest.TestLoader()
            suite = loader.discover("tests/", pattern='test_*.py')
            runner = unittest.TextTestRunner()
            runner.run(suite)
            
            cov.stop()
            cov.save()
            
            # Générer le rapport
            report = cov.report()
            html_report = cov.html_report(directory="coverage_report")
            
            return {
                "status": "success",
                "message": "Couverture de test générée avec succès",
                "coverage_percentage": report,
                "html_report_path": "coverage_report/index.html"
            }
        except Exception as e:
            self.logger.error(f"Erreur lors de la génération de la couverture de test: {str(e)}")
            return {
                "status": "error",
                "message": f"Erreur lors de la génération de la couverture de test: {str(e)}"
            }
            
    def manage_bug_reports(self, bug_data: Dict) -> Dict:
        """Gère les rapports de bugs"""
        self.logger.info("Gestion d'un rapport de bug")
        
        import uuid
        
        bug_id = str(uuid.uuid4())
        
        # Dans une implémentation réelle, cela serait stocké dans une base de données
        # ou un système de suivi comme JIRA
        bug_entry = {
            "id": bug_id,
            "title": bug_data.get("title", "Bug sans titre"),
            "description": bug_data.get("description", ""),
            "severity": bug_data.get("severity", "medium"),
            "status": "open",
            "reported_by": bug_data.get("reported_by", "unknown"),
            "reported_at": datetime.now().isoformat(),
            "steps_to_reproduce": bug_data.get("steps_to_reproduce", ""),
            "expected_behavior": bug_data.get("expected_behavior", ""),
            "actual_behavior": bug_data.get("actual_behavior", "")
        }
        
        # Pour cet exemple, on stockera dans une liste
        if not hasattr(self, 'bug_reports'):
            self.bug_reports = {}
        
        self.bug_reports[bug_id] = bug_entry
        
        return {
            "status": "success",
            "message": "Rapport de bug enregistré avec succès",
            "bug_id": bug_id
        }
        
    def create_quality_checklists(self) -> Dict:
        """Crée les checklists qualité avant release"""
        self.logger.info("Création des checklists qualité")
        
        checklists = {
            "pre_deployment": [
                "Tous les tests unitaires passent",
                "Tous les tests d'intégration passent",
                "Tests de performance effectués",
                "Documentation mise à jour",
                "Code review effectuée",
                "Sécurité auditée",
                "Variables d'environnement configurées"
            ],
            "pre_release": [
                "Tous les tests de bout en bout passent",
                "Tests de sécurité effectués",
                "Performance vérifiée",
                "Documentation utilisateur complète",
                "Guide d'installation à jour",
                "Procédures de backup configurées",
                "Monitoring configuré"
            ],
            "post_release": [
                "Application déployée avec succès",
                "Tests de bout en bout validés en production",
                "Monitoring actif",
                "Alertes configurées",
                "Backup effectué"
            ]
        }
        
        # Créer un document pour chaque checklist
        checklist_docs = {}
        for checklist_name, checklist_items in checklists.items():
            content = f"# Checklist {checklist_name.replace('_', ' ').title()}\n\n"
            for i, item in enumerate(checklist_items, 1):
                content += f"- [ ] {item}\n"
                
            doc_id = self._create_documentation(
                f"checklist_{checklist_name}",
                f"CHECKLIST_{checklist_name.upper()}.md",
                content,
                "checklist",
                "1.0.0"
            )
            checklist_docs[checklist_name] = doc_id
            
        return {
            "status": "success",
            "message": "Checklists qualité créées avec succès",
            "checklist_docs": checklist_docs
        }
        
    def get_test_results(self, test_run_id: str = None) -> Dict:
        """Récupère les résultats de tests"""
        self.logger.info("Récupération des résultats de tests")
        
        if test_run_id:
            if test_run_id in self.tests_db:
                return {
                    "status": "success",
                    "test_run": self.tests_db[test_run_id]
                }
            else:
                return {
                    "status": "error",
                    "message": "Test run non trouvé"
                }
        else:
            return {
                "status": "success",
                "test_runs": list(self.tests_db.values()),
                "count": len(self.tests_db)
            }
            
    def run(self) -> Dict:
        """Exécute les tâches de base de l'agent"""
        self.logger.info("Démarrage de l'Agent Documentation & QA...")
        
        # Vérifier l'état du système
        doc_count = len(self.docs_db)
        test_run_count = len(self.tests_db)
        
        return {
            "status": "running",
            "message": "Agent Documentation & QA opérationnel",
            "documentation_count": doc_count,
            "test_run_count": test_run_count,
            "features": [
                "Génération de documentation technique",
                "Génération de guide utilisateur",
                "Tests unitaires automatisés",
                "Tests d'intégration",
                "Tests de bout en bout",
                "Couverture de test",
                "Gestion des rapports de bugs",
                "Checklists qualité"
            ]
        }

# Point d'entrée pour l'exécution de l'agent
if __name__ == "__main__":
    # Exemple d'utilisation
    agent = AgentDocumentationQA()
    
    # Générer la documentation
    project_info = {
        "name": "Business Express",
        "description": "Application de gestion de business express",
        "authors": "Équipe Business Express",
        "license": "MIT"
    }
    
    readme_result = agent.generate_readme(project_info)
    print("Génération README:", json.dumps(readme_result, indent=2, ensure_ascii=False))
    
    # Générer les endpoints API pour l'exemple
    endpoints = [
        {
            "name": "Créer un utilisateur",
            "method": "POST",
            "path": "/api/users",
            "description": "Crée un nouvel utilisateur",
            "parameters": [
                {"name": "name", "type": "string", "required": "Oui", "description": "Nom de l'utilisateur"},
                {"name": "email", "type": "string", "required": "Oui", "description": "Email de l'utilisateur"},
                {"name": "password", "type": "string", "required": "Oui", "description": "Mot de passe de l'utilisateur"}
            ],
            "response": {
                "id": "string",
                "name": "string",
                "email": "string",
                "token": "string"
            }
        }
    ]
    
    api_docs_result = agent.generate_api_docs(endpoints)
    print("Génération API docs:", json.dumps(api_docs_result, indent=2, ensure_ascii=False))
    
    # Générer le guide utilisateur
    features = [
        {
            "name": "Suivi des livraisons",
            "description": "Permet de suivre les livraisons en temps réel",
            "instructions": "Accédez à la section 'Livraisons' et utilisez les filtres pour trouver vos livraisons"
        }
    ]
    
    user_guide_result = agent.generate_user_guide(features)
    print("Génération guide utilisateur:", json.dumps(user_guide_result, indent=2, ensure_ascii=False))
    
    # Exécuter les tests (simulés)
    # Pour cet exemple, nous n'avons pas de vrais tests à exécuter
    print("Tests unitaires: Non exécutés car aucun test n'existe")
    
    # Générer les checklists qualité
    checklists_result = agent.create_quality_checklists()
    print("Génération checklists:", json.dumps(checklists_result, indent=2, ensure_ascii=False))
    
    # Exécuter l'agent
    run_result = agent.run()
    print("État de l'agent:", json.dumps(run_result, indent=2, ensure_ascii=False))