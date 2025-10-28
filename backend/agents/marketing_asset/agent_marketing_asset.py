"""
Agent "Marketing Asset" - Script de fonctionnement
"""
import os
import json
import uuid
from typing import Dict, List
from dataclasses import dataclass
from datetime import datetime
import boto3
from google.cloud import storage
import logging
from PIL import Image, ImageDraw, ImageFont
import qrcode
from io import BytesIO

class AssetData:
    def __init__(self, user_id: str, asset_type: str, content: Dict, metadata: Dict = None):
        self.user_id = user_id
        self.asset_type = asset_type
        self.content = content
        self.metadata = metadata

class AgentMarketingAsset:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.storage_service = None
        self._initialize_storage()
        
    def _initialize_storage(self):
        """Initialise le service de stockage"""
        # Vérifier si AWS S3 est configuré
        if os.getenv("AWS_ACCESS_KEY_ID") and os.getenv("AWS_SECRET_ACCESS_KEY"):
            self.storage_service = "aws"
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
                aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
                region_name=os.getenv("AWS_REGION", "us-east-1")
            )
            self.bucket_name = os.getenv("S3_BUCKET_NAME", "business-express-assets")
        # Vérifier si Google Cloud Storage est configuré
        elif os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
            self.storage_service = "gcs"
            self.gcs_client = storage.Client()
            self.bucket_name = os.getenv("GCS_BUCKET_NAME", "business-express-assets")
        else:
            self.storage_service = "local"
            self.local_storage_path = "assets/"
            if not os.path.exists(self.local_storage_path):
                os.makedirs(self.local_storage_path)
                
    def generate_flyer(self, business_data: Dict) -> AssetData:
        """Génère un flyer marketing"""
        self.logger.info(f"Génération d'un flyer pour {business_data.get('service_name', 'Service')}")
        
        # Texte du flyer
        flyer_text = f"""
{business_data.get('service_name', 'Service de Livraison Express')}

Livrez tous vos colis, documents et repas, 
RAPIDEMENT et partout dans la ville !
Tarif unique : {business_data.get('tarif', '500 FCFA')}/course
Service fiable, rapide, sécurisé

Pour boutiques, particuliers, étudiants

Paiement Mobile Money
Commandez sur WhatsApp : {business_data.get('whatsapp', '[NUMERO_TELEPHONE]')}

Essayez la livraison gratuite pour votre première course !
        """
        
        # Concept visuel
        visual_concept = {
            "couleurs": ["#FF7F00", "#1A237E", "#43A047"],  # Orange, Bleu foncé, Vert vif
            "elements": ["logo", "icone_velo", "icone_colis"],
            "layout": "vertical",
            "typographie": "Montserrat"
        }
        
        content = {
            "texte": flyer_text,
            "concept_visuel": visual_concept
        }
        
        # Créer l'asset
        asset = AssetData(
            user_id=business_data.get("user_id", "default"),
            asset_type="flyer",
            content=content,
            metadata={
                "ville": business_data.get("ville", "Non spécifiée"),
                "date_creation": datetime.now().isoformat()
            }
        )
        
        return asset
        
    def generate_social_posts(self, business_data: Dict) -> Dict[str, AssetData]:
        """Génère des posts pour les réseaux sociaux"""
        self.logger.info("Génération de posts pour les réseaux sociaux")
        
        # Post WhatsApp
        whatsapp_post = f"""
Hello {business_data.get('ville', 'ville')} ! 🚴‍♂️ 
Nouveau service ultra rapide pour livrer colis, repas et documents en toute sécurité. 
Tarif : {business_data.get('tarif', '500 FCFA')}/zone, livraison express à domicile. 
Premier essai GRATUIT ! 
Contactez-nous : {business_data.get('whatsapp', '[NUMERO_TELEPHONE]')}
        """
        
        # Post Facebook
        facebook_post = f"""
🚀 NOUVEAU SERVICE À {business_data.get('ville', 'VILLE').upper()} !

{business_data.get('service_name', 'Business Express Douala')} lance son service de livraison express pour particuliers, boutiques et restaurants.

✅ Livraison rapide et sécurisée
✅ Tarif unique : {business_data.get('tarif', '500 FCFA')}/course
✅ Disponible dans les quartiers {business_data.get('quartiers', 'principaux')}
✅ Paiement par Mobile Money (Orange Money, MTN Mobile Money, Wave)

Contactez-nous dès maintenant pour votre première livraison GRATUITE !
WhatsApp : {business_data.get('whatsapp', '[NUMERO_TELEPHONE]')}

#LivraisonExpress #{business_data.get('ville', 'Ville')} #ServiceLocal
        """
        
        # Créer les assets
        whatsapp_asset = AssetData(
            user_id=business_data.get("user_id", "default"),
            asset_type="social_post_whatsapp",
            content={"texte": whatsapp_post},
            metadata={
                "plateforme": "WhatsApp",
                "ville": business_data.get("ville", "Non spécifiée"),
                "date_creation": datetime.now().isoformat()
            }
        )
        
        facebook_asset = AssetData(
            user_id=business_data.get("user_id", "default"),
            asset_type="social_post_facebook",
            content={"texte": facebook_post},
            metadata={
                "plateforme": "Facebook",
                "ville": business_data.get("ville", "Non spécifiée"),
                "date_creation": datetime.now().isoformat()
            }
        )
        
        return {
            "whatsapp": whatsapp_asset,
            "facebook": facebook_asset
        }
        
    def generate_audio_script(self, business_data: Dict) -> AssetData:
        """Génère un script audio pour le démarchage téléphonique"""
        self.logger.info("Génération d'un script audio")
        
        audio_script = f"""
Bonjour ! C'est {business_data.get('service_name', 'Business Express')} à {business_data.get('ville', 'ville')}. 
Nous livrons vos colis, repas et documents rapidement, en toute sécurité, 
pour seulement {business_data.get('tarif', '500 FCFA')} par course. 
Essayez la livraison gratuite aujourd'hui ! 
Contactez {business_data.get('service_name', 'Business Express')} au {business_data.get('whatsapp', '[NUMERO_TELEPHONE]')}.
        """
        
        asset = AssetData(
            user_id=business_data.get("user_id", "default"),
            asset_type="audio_script",
            content={"texte": audio_script},
            metadata={
                "ville": business_data.get("ville", "Non spécifiée"),
                "date_creation": datetime.now().isoformat()
            }
        )
        
        return asset
        
    def generate_video_storyboard(self, business_data: Dict) -> AssetData:
        """Génère un storyboard pour une vidéo courte"""
        self.logger.info("Génération d'un storyboard vidéo")
        
        storyboard = {
            "titre": f"{business_data.get('service_name', 'Service Express')} - {business_data.get('ville', 'Ville')}",
            "scenes": [
                {
                    "numero": 1,
                    "duree": "3s",
                    "description": f"Logo {business_data.get('service_name', 'Service Express')} avec jingle",
                    "texte": business_data.get('service_name', 'Service Express'),
                    "visuel": "Logo animé"
                },
                {
                    "numero": 2,
                    "duree": "4s",
                    "description": "Livreur en action avec vélo/moto",
                    "texte": "Livraison rapide et fiable",
                    "visuel": f"Livreur {business_data.get('transport', 'vélo')} en mouvement"
                },
                {
                    "numero": 3,
                    "duree": "3s",
                    "description": "Clients satisfaits recevant leurs colis",
                    "texte": "Satisfaction garantie",
                    "visuel": "Clients souriants"
                },
                {
                    "numero": 4,
                    "duree": "3s",
                    "description": "Appel à l'action",
                    "texte": f"Contactez-nous au {business_data.get('whatsapp', '[NUMERO_TELEPHONE]')} !",
                    "visuel": "Numéro WhatsApp + logo"
                }
            ]
        }
        
        asset = AssetData(
            user_id=business_data.get("user_id", "default"),
            asset_type="video_storyboard",
            content=storyboard,
            metadata={
                "ville": business_data.get("ville", "Non spécifiée"),
                "date_creation": datetime.now().isoformat()
            }
        )
        
        return asset
        
    def create_visual_assets(self, asset_data: AssetData) -> Dict:
        """Crée des assets visuels (images, QR codes, etc.)"""
        self.logger.info(f"Création d'assets visuels pour {asset_data.asset_type}")
        
        created_assets = {}
        
        if asset_data.asset_type == "flyer":
            # Créer une image de flyer simple
            flyer_image = self._create_flyer_image(asset_data.content)
            created_assets["flyer_image"] = flyer_image
            
        # Créer un QR code pour le WhatsApp
        if "whatsapp" in str(asset_data.content) or asset_data.metadata.get("whatsapp"):
            whatsapp_number = asset_data.metadata.get("whatsapp") or self._extract_whatsapp_number(str(asset_data.content))
            if whatsapp_number:
                qr_code = self._create_qr_code(f"https://wa.me/{whatsapp_number.replace('+', '')}")
                created_assets["qr_code"] = qr_code
                
        return created_assets
        
    def _create_flyer_image(self, content: Dict) -> bytes:
        """Crée une image de flyer"""
        # Créer une image simple avec PIL
        width, height = 800, 1200
        image = Image.new('RGB', (width, height), color='#FFFFFF')
        draw = ImageDraw.Draw(image)
        
        # Ajouter du texte (simplifié)
        try:
            # Utiliser une police par défaut
            font = ImageFont.load_default()
        except:
            font = ImageFont.load_default()
            
        # Ajouter le texte du flyer
        text = content.get("texte", "Flyer Business Express")
        lines = text.split('\n')
        
        y_position = 100
        for line in lines:
            draw.text((50, y_position), line, fill='#000000', font=font)
            y_position += 40
            
        # Convertir en bytes
        img_byte_arr = BytesIO()
        image.save(img_byte_arr, format='PNG')
        return img_byte_arr.getvalue()
        
    def _create_qr_code(self, data: str) -> bytes:
        """Crée un QR code"""
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convertir en bytes
        img_byte_arr = BytesIO()
        img.save(img_byte_arr, format='PNG')
        return img_byte_arr.getvalue()
        
    def _extract_whatsapp_number(self, text: str) -> str:
        """Extrait le numéro WhatsApp du texte"""
        # Recherche simple de numéro dans le texte
        import re
        pattern = r'(\+?\d{1,4}[-.\s]?)?\(\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}'
        matches = re.findall(pattern, text)
        return matches[0] if matches else ""
        
    def store_asset(self, asset_data: AssetData) -> Dict:
        """Stocke un asset dans le cloud ou localement"""
        self.logger.info(f"Stockage de l'asset {asset_data.asset_type}")
        
        # Générer un ID unique pour l'asset
        asset_id = str(uuid.uuid4())
        
        # Préparer les données à stocker
        asset_dict = {
            "id": asset_id,
            "user_id": asset_data.user_id,
            "type": asset_data.asset_type,
            "content": asset_data.content,
            "metadata": asset_data.metadata,
            "date_creation": datetime.now().isoformat()
        }
        
        if self.storage_service == "aws":
            return self._store_to_s3(asset_dict, asset_id)
        elif self.storage_service == "gcs":
            return self._store_to_gcs(asset_dict, asset_id)
        else:
            return self._store_locally(asset_dict, asset_id)
            
    def _store_to_s3(self, asset_dict: Dict, asset_id: str) -> Dict:
        """Stocke un asset dans AWS S3"""
        try:
            key = f"assets/{asset_dict['user_id']}/{asset_id}.json"
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=json.dumps(asset_dict, ensure_ascii=False),
                ContentType='application/json'
            )
            
            public_url = f"https://{self.bucket_name}.s3.amazonaws.com/{key}"
            return {
                "status": "success",
                "asset_id": asset_id,
                "url": public_url,
                "storage_type": "aws_s3"
            }
        except Exception as e:
            self.logger.error(f"Erreur lors du stockage S3: {str(e)}")
            return {
                "status": "error",
                "message": f"Erreur S3: {str(e)}"
            }
            
    def _store_to_gcs(self, asset_dict: Dict, asset_id: str) -> Dict:
        """Stocke un asset dans Google Cloud Storage"""
        try:
            bucket = self.gcs_client.bucket(self.bucket_name)
            blob = bucket.blob(f"assets/{asset_dict['user_id']}/{asset_id}.json")
            blob.upload_from_string(
                json.dumps(asset_dict, ensure_ascii=False),
                content_type='application/json'
            )
            
            public_url = f"https://storage.googleapis.com/{self.bucket_name}/assets/{asset_dict['user_id']}/{asset_id}.json"
            return {
                "status": "success",
                "asset_id": asset_id,
                "url": public_url,
                "storage_type": "google_cloud_storage"
            }
        except Exception as e:
            self.logger.error(f"Erreur lors du stockage GCS: {str(e)}")
            return {
                "status": "error",
                "message": f"Erreur GCS: {str(e)}"
            }
            
    def _store_locally(self, asset_dict: Dict, asset_id: str) -> Dict:
        """Stocke un asset localement"""
        try:
            file_path = os.path.join(self.local_storage_path, f"{asset_id}.json")
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(asset_dict, f, ensure_ascii=False, indent=2)
                
            return {
                "status": "success",
                "asset_id": asset_id,
                "file_path": file_path,
                "storage_type": "local"
            }
        except Exception as e:
            self.logger.error(f"Erreur lors du stockage local: {str(e)}")
            return {
                "status": "error",
                "message": f"Erreur locale: {str(e)}"
            }
            
    def version_asset(self, asset_id: str, new_content: Dict) -> Dict:
        """Versionne un asset"""
        self.logger.info(f"Versionnage de l'asset {asset_id}")
        
        # Pour le moment, on stocke simplement la nouvelle version
        # Dans une implémentation complète, on gérerait l'historique
        return {
            "status": "success",
            "message": "Asset versionné",
            "new_version_id": str(uuid.uuid4())
        }
        
    def get_asset_url(self, asset_id: str) -> Dict:
        """Récupère l'URL d'un asset"""
        self.logger.info(f"Récupération de l'URL pour l'asset {asset_id}")
        
        if self.storage_service == "aws":
            public_url = f"https://{self.bucket_name}.s3.amazonaws.com/assets/{asset_id}.json"
            return {
                "status": "success",
                "url": public_url
            }
        elif self.storage_service == "gcs":
            public_url = f"https://storage.googleapis.com/{self.bucket_name}/assets/{asset_id}.json"
            return {
                "status": "success",
                "url": public_url
            }
        else:
            file_path = os.path.join(self.local_storage_path, f"{asset_id}.json")
            return {
                "status": "success",
                "file_path": file_path
            }
            
    def run(self, business_data: Dict) -> Dict:
        """Exécute toutes les tâches de l'agent Marketing Asset"""
        self.logger.info("Démarrage de l'Agent Marketing Asset...")
        
        # Générer tous les assets
        flyer_asset = self.generate_flyer(business_data)
        social_posts_assets = self.generate_social_posts(business_data)
        audio_script_asset = self.generate_audio_script(business_data)
        video_storyboard_asset = self.generate_video_storyboard(business_data)
        
        # Créer les assets visuels
        flyer_visuals = self.create_visual_assets(flyer_asset)
        
        # Stocker les assets
        stored_flyer = self.store_asset(flyer_asset)
        stored_whatsapp_post = self.store_asset(social_posts_assets["whatsapp"])
        stored_facebook_post = self.store_asset(social_posts_assets["facebook"])
        stored_audio_script = self.store_asset(audio_script_asset)
        stored_video_storyboard = self.store_asset(video_storyboard_asset)
        
        return {
            "flyer": stored_flyer,
            "social_posts": {
                "whatsapp": stored_whatsapp_post,
                "facebook": stored_facebook_post
            },
            "audio_script": stored_audio_script,
            "video_storyboard": stored_video_storyboard,
            "visual_assets": flyer_visuals,
            "status": "completed"
        }

# Point d'entrée pour l'exécution de l'agent
if __name__ == "__main__":
    # Exemple d'utilisation
    business_data = {
        "user_id": "user123",
        "ville": "Abidjan",
        "service_name": "Business Express Abidjan",
        "tarif": "500 FCFA",
        "transport": "vélo",
        "quartiers": "Cocody, Plateau",
        "whatsapp": "+225 01 23 45 67 89"
    }
    
    agent = AgentMarketingAsset()
    result = agent.run(business_data)
    print(json.dumps(result, indent=2, ensure_ascii=False))
