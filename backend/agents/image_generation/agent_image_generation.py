"""
Agent "Image Generation" - Script de fonctionnement
"""
import os
import json
import requests
import uuid
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime
import logging
from PIL import Image
import io

@dataclass
class ImageGenerationConfig:
    """Configuration pour la génération d'images"""
    api_endpoint: str = "https://image.pollinations.ai/prompt"
    default_params: Dict = None
    width: int = 1024
    height: int = 1024
    model: str = "flux"
    nologo: bool = True
    enhance: bool = True

class AgentImageGeneration:
    def __init__(self, config: ImageGenerationConfig = None):
        self.logger = logging.getLogger(__name__)
        self.config = config or ImageGenerationConfig()
        
        # Dossier de stockage des images
        self.images_dir = "assets/images"
        if not os.path.exists(self.images_dir):
            os.makedirs(self.images_dir, exist_ok=True)
            
    def generate_image(self, prompt: str, scene_number: Optional[int] = None, 
                      width: int = None, height: int = None, model: str = None) -> Dict:
        """Génère une image à partir d'un prompt"""
        self.logger.info(f"Génération d'image pour le prompt: {prompt[:50]}...")
        
        # Utiliser les paramètres par défaut ou les paramètres fournis
        width = width or self.config.width
        height = height or self.config.height
        model = model or self.config.model
        
        # Construire l'URL de l'API
        params = {
            "prompt": prompt,
            "width": width,
            "height": height,
            "model": model,
            "nologo": self.config.nologo,
            "enhance": self.config.enhance
        }
        
        try:
            # Appeler l'API Pollinations
            response = requests.get(self.config.api_endpoint, params=params)
            response.raise_for_status()
            
            # Générer un nom de fichier unique
            file_id = str(uuid.uuid4())
            filename = f"image_{file_id}.png"
            if scene_number:
                filename = f"scene_{scene_number}_{file_id}.png"
                
            # Sauvegarder l'image
            file_path = os.path.join(self.images_dir, filename)
            with open(file_path, 'wb') as f:
                f.write(response.content)
                
            # Vérifier la qualité de l'image
            is_valid = self.validate_image_quality(file_path)
            
            return {
                "status": "success",
                "image_path": file_path,
                "filename": filename,
                "prompt": prompt,
                "dimensions": {"width": width, "height": height},
                "model": model,
                "quality_valid": is_valid,
                "file_size": os.path.getsize(file_path)
            }
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Erreur lors de la génération de l'image: {str(e)}")
            return {
                "status": "error",
                "message": f"Erreur API: {str(e)}"
            }
        except Exception as e:
            self.logger.error(f"Erreur lors de la génération de l'image: {str(e)}")
            return {
                "status": "error",
                "message": f"Erreur interne: {str(e)}"
            }
            
    def generate_batch(self, prompts: List[str], scene_numbers: List[int] = None) -> List[Dict]:
        """Génère un batch d'images"""
        self.logger.info(f"Génération d'un batch de {len(prompts)} images")
        
        results = []
        for i, prompt in enumerate(prompts):
            scene_num = scene_numbers[i] if scene_numbers else None
            result = self.generate_image(prompt, scene_num)
            results.append(result)
            
        return results
        
    def validate_image_quality(self, image_path: str, min_size_kb: int = 50) -> bool:
        """Valide la qualité d'une image"""
        try:
            # Vérifier la taille du fichier
            file_size_kb = os.path.getsize(image_path) / 1024
            if file_size_kb < min_size_kb:
                self.logger.warning(f"Image {image_path} trop petite: {file_size_kb} KB")
                return False
                
            # Vérifier l'intégrité de l'image
            with Image.open(image_path) as img:
                # Vérifier que l'image peut être ouverte et a des dimensions valides
                width, height = img.size
                if width < 100 or height < 100:
                    self.logger.warning(f"Image {image_path} a des dimensions trop petites: {width}x{height}")
                    return False
                    
            return True
        except Exception as e:
            self.logger.error(f"Erreur lors de la validation de l'image {image_path}: {str(e)}")
            return False
            
    def generate_business_related_images(self, business_context: Dict) -> Dict:
        """Génère des images liées à un business spécifique"""
        self.logger.info(f"Génération d'images pour le business à {business_context.get('ville', 'ville')}")
        
        # Créer des prompts basés sur le contexte du business
        base_prompts = [
            f"Business delivery scene in {business_context.get('ville', 'city')}, "
            f"professional delivery person with {business_context.get('transport', 'vehicle')}, "
            f"clean and modern style, realistic, high quality",
            
            f"Marketing flyer design for {business_context.get('service_name', 'delivery service')} "
            f"in {business_context.get('ville', 'city')}, "
            f"professional layout with {business_context.get('transport', 'vehicle')}, "
            f"vibrant colors, modern design",
            
            f"Dashboard interface showing delivery statistics in {business_context.get('ville', 'city')}, "
            f"digital analytics screen, clean UI, professional colors"
        ]
        
        # Générer les images
        results = self.generate_batch(base_prompts, [1, 2, 3])
        
        return {
            "status": "success",
            "images": results,
            "context": business_context
        }
        
    def generate_marketing_images(self, marketing_context: Dict) -> Dict:
        """Génère des images pour le marketing"""
        self.logger.info("Génération d'images marketing")
        
        # Créer des prompts pour des images marketing
        marketing_prompts = [
            f"Professional delivery service promotional image in {marketing_context.get('ville', 'city')}, "
            f"showing {marketing_context.get('transport', 'vehicle')} in action, "
            f"happy customers, modern and clean design",
            
            f"Mobile app interface mockup for {marketing_context.get('service_name', 'delivery app')}, "
            f"displaying delivery tracking, professional UI design, modern smartphone",
            
            f"Success metrics dashboard for delivery business in {marketing_context.get('ville', 'city')}, "
            f"showing revenue and delivery statistics, professional data visualization"
        ]
        
        # Générer les images
        results = self.generate_batch(marketing_prompts, [4, 5, 6])
        
        return {
            "status": "success",
            "images": results,
            "context": marketing_context
        }
        
    def get_image_info(self, image_path: str) -> Dict:
        """Récupère les informations d'une image"""
        try:
            with Image.open(image_path) as img:
                width, height = img.size
                format = img.format
                mode = img.mode
                
            file_size = os.path.getsize(image_path)
            
            return {
                "status": "success",
                "info": {
                    "path": image_path,
                    "width": width,
                    "height": height,
                    "format": format,
                    "mode": mode,
                    "file_size": file_size,
                    "file_size_mb": round(file_size / (1024 * 1024), 2)
                }
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Erreur lors de la récupération des infos: {str(e)}"
            }
            
    def optimize_image(self, image_path: str, quality: int = 85) -> Dict:
        """Optimise une image (compression, redimensionnement)"""
        try:
            # Charger l'image
            with Image.open(image_path) as img:
                # Créer un nom de fichier optimisé
                base_name = os.path.splitext(image_path)[0]
                optimized_path = f"{base_name}_optimized.jpg"
                
                # Sauvegarder avec la qualité spécifiée
                img.save(optimized_path, "JPEG", quality=quality, optimize=True)
                
            return {
                "status": "success",
                "optimized_path": optimized_path,
                "original_size": os.path.getsize(image_path),
                "optimized_size": os.path.getsize(optimized_path),
                "compression_ratio": round(os.path.getsize(optimized_path) / os.path.getsize(image_path), 2)
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Erreur lors de l'optimisation: {str(e)}"
            }
            
    def run(self) -> Dict:
        """Exécute les tâches de base de l'agent"""
        self.logger.info("Démarrage de l'Agent Image Generation...")
        
        # Vérifier l'état du système
        image_count = len([f for f in os.listdir(self.images_dir) if f.endswith(('.png', '.jpg', '.jpeg'))])
        
        return {
            "status": "running",
            "message": "Agent Image Generation opérationnel",
            "image_count": image_count,
            "features": [
                "Génération d'images avec Pollinations.AI",
                "Génération en batch",
                "Validation de la qualité",
                "Optimisation des images",
                "Génération d'images business",
                "Génération d'images marketing"
            ]
        }

# Point d'entrée pour l'exécution de l'agent
if __name__ == "__main__":
    # Exemple d'utilisation
    agent = AgentImageGeneration()
    
    # Générer une image simple
    result = agent.generate_image(
        prompt="Business delivery scene in Abidjan, professional delivery person with bicycle, clean and modern style",
        scene_number=1
    )
    print("Génération d'image:", json.dumps(result, indent=2, ensure_ascii=False))
    
    # Générer des images business
    business_context = {
        "ville": "Abidjan",
        "service_name": "Business Express Abidjan",
        "transport": "vélo",
        "quartiers": "Cocody, Plateau"
    }
    
    business_images = agent.generate_business_related_images(business_context)
    print("Images business:", json.dumps(business_images, indent=2, ensure_ascii=False))
    
    # Exécuter l'agent
    run_result = agent.run()
    print("État de l'agent:", json.dumps(run_result, indent=2, ensure_ascii=False))