"""
Agent "Gestion du stockage cloud" - Script de fonctionnement
"""
import os
import json
import uuid
from typing import Dict, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
import boto3
from google.cloud import storage
from botocore.exceptions import ClientError

@dataclass
class AssetMetadata:
    asset_id: str
    user_id: str
    filename: str
    file_size: int
    content_type: str
    upload_date: str
    expiration_date: str = None
    access_url: str = None
    is_public: bool = False

class AgentCloudStorage:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.storage_service = None
        self._initialize_storage()
        
        # Simuler une base de données en mémoire pour les métadonnées
        self.metadata_db = {}
        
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
            self.local_storage_path = "cloud_storage/"
            if not os.path.exists(self.local_storage_path):
                os.makedirs(self.local_storage_path)
                
    def upload_asset(self, user_id: str, file_content: bytes, filename: str, 
                    content_type: str = "application/octet-stream", is_public: bool = False) -> Dict:
        """Télécharge un asset dans le cloud"""
        self.logger.info(f"Téléchargement de l'asset {filename} pour l'utilisateur {user_id}")
        
        # Générer un ID unique pour l'asset
        asset_id = str(uuid.uuid4())
        
        # Déterminer le chemin de stockage
        storage_path = f"assets/{user_id}/{asset_id}/{filename}"
        
        try:
            if self.storage_service == "aws":
                return self._upload_to_s3(asset_id, user_id, file_content, storage_path, filename, content_type, is_public)
            elif self.storage_service == "gcs":
                return self._upload_to_gcs(asset_id, user_id, file_content, storage_path, filename, content_type, is_public)
            else:
                return self._upload_locally(asset_id, user_id, file_content, storage_path, filename, content_type)
        except Exception as e:
            self.logger.error(f"Erreur lors du téléchargement: {str(e)}")
            return {
                "status": "error",
                "message": f"Erreur lors du téléchargement: {str(e)}"
            }
            
    def _upload_to_s3(self, asset_id: str, user_id: str, file_content: bytes, 
                     storage_path: str, filename: str, content_type: str, is_public: bool) -> Dict:
        """Télécharge un asset dans AWS S3"""
        try:
            # Télécharger le fichier
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=storage_path,
                Body=file_content,
                ContentType=content_type,
                ACL='public-read' if is_public else 'private'
            )
            
            # Générer l'URL d'accès
            if is_public:
                access_url = f"https://{self.bucket_name}.s3.amazonaws.com/{storage_path}"
            else:
                # Générer une URL signée valable 1 heure
                access_url = self.s3_client.generate_presigned_url(
                    'get_object',
                    Params={'Bucket': self.bucket_name, 'Key': storage_path},
                    ExpiresIn=3600
                )
                
            # Stocker les métadonnées
            metadata = AssetMetadata(
                asset_id=asset_id,
                user_id=user_id,
                filename=filename,
                file_size=len(file_content),
                content_type=content_type,
                upload_date=datetime.now().isoformat(),
                access_url=access_url,
                is_public=is_public
            )
            
            self.metadata_db[asset_id] = metadata
            
            return {
                "status": "success",
                "message": "Asset téléchargé avec succès",
                "asset_id": asset_id,
                "access_url": access_url,
                "storage_type": "aws_s3"
            }
        except ClientError as e:
            return {
                "status": "error",
                "message": f"Erreur AWS S3: {str(e)}"
            }
            
    def _upload_to_gcs(self, asset_id: str, user_id: str, file_content: bytes, 
                      storage_path: str, filename: str, content_type: str, is_public: bool) -> Dict:
        """Télécharge un asset dans Google Cloud Storage"""
        try:
            bucket = self.gcs_client.bucket(self.bucket_name)
            blob = bucket.blob(storage_path)
            blob.upload_from_string(file_content, content_type=content_type)
            
            if is_public:
                blob.make_public()
                access_url = blob.public_url
            else:
                # Générer une URL signée valable 1 heure
                access_url = blob.generate_signed_url(
                    version="v4",
                    expiration=datetime.now() + timedelta(hours=1),
                    method="GET"
                )
                
            # Stocker les métadonnées
            metadata = AssetMetadata(
                asset_id=asset_id,
                user_id=user_id,
                filename=filename,
                file_size=len(file_content),
                content_type=content_type,
                upload_date=datetime.now().isoformat(),
                access_url=access_url,
                is_public=is_public
            )
            
            self.metadata_db[asset_id] = metadata
            
            return {
                "status": "success",
                "message": "Asset téléchargé avec succès",
                "asset_id": asset_id,
                "access_url": access_url,
                "storage_type": "google_cloud_storage"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Erreur Google Cloud Storage: {str(e)}"
            }
            
    def _upload_locally(self, asset_id: str, user_id: str, file_content: bytes, 
                       storage_path: str, filename: str, content_type: str) -> Dict:
        """Télécharge un asset localement"""
        try:
            # Créer les dossiers nécessaires
            full_path = os.path.join(self.local_storage_path, storage_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            # Écrire le fichier
            with open(full_path, 'wb') as f:
                f.write(file_content)
                
            # Générer une URL d'accès locale
            access_url = f"file://{full_path}"
            
            # Stocker les métadonnées
            metadata = AssetMetadata(
                asset_id=asset_id,
                user_id=user_id,
                filename=filename,
                file_size=len(file_content),
                content_type=content_type,
                upload_date=datetime.now().isoformat(),
                access_url=access_url
            )
            
            self.metadata_db[asset_id] = metadata
            
            return {
                "status": "success",
                "message": "Asset téléchargé avec succès",
                "asset_id": asset_id,
                "file_path": full_path,
                "storage_type": "local"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Erreur de stockage local: {str(e)}"
            }
            
    def get_asset(self, asset_id: str, user_id: str) -> Dict:
        """Récupère un asset"""
        self.logger.info(f"Récupération de l'asset {asset_id} pour l'utilisateur {user_id}")
        
        # Vérifier que l'asset existe
        if asset_id not in self.metadata_db:
            return {
                "status": "error",
                "message": "Asset non trouvé"
            }
            
        metadata = self.metadata_db[asset_id]
        
        # Vérifier que l'utilisateur a le droit d'accéder à cet asset
        if metadata.user_id != user_id:
            return {
                "status": "error",
                "message": "Accès refusé"
            }
            
        return {
            "status": "success",
            "asset": {
                "id": metadata.asset_id,
                "filename": metadata.filename,
                "file_size": metadata.file_size,
                "content_type": metadata.content_type,
                "upload_date": metadata.upload_date,
                "access_url": metadata.access_url,
                "is_public": metadata.is_public
            }
        }
        
    def delete_asset(self, asset_id: str, user_id: str) -> Dict:
        """Supprime un asset"""
        self.logger.info(f"Suppression de l'asset {asset_id} pour l'utilisateur {user_id}")
        
        # Vérifier que l'asset existe
        if asset_id not in self.metadata_db:
            return {
                "status": "error",
                "message": "Asset non trouvé"
            }
            
        metadata = self.metadata_db[asset_id]
        
        # Vérifier que l'utilisateur a le droit de supprimer cet asset
        if metadata.user_id != user_id:
            return {
                "status": "error",
                "message": "Accès refusé"
            }
            
        try:
            # Supprimer du stockage
            if self.storage_service == "aws":
                storage_path = f"assets/{user_id}/{asset_id}/{metadata.filename}"
                self.s3_client.delete_object(Bucket=self.bucket_name, Key=storage_path)
            elif self.storage_service == "gcs":
                storage_path = f"assets/{user_id}/{asset_id}/{metadata.filename}"
                bucket = self.gcs_client.bucket(self.bucket_name)
                blob = bucket.blob(storage_path)
                blob.delete()
            else:
                file_path = metadata.access_url.replace("file://", "")
                if os.path.exists(file_path):
                    os.remove(file_path)
                    
            # Supprimer les métadonnées
            del self.metadata_db[asset_id]
            
            return {
                "status": "success",
                "message": "Asset supprimé avec succès"
            }
        except Exception as e:
            self.logger.error(f"Erreur lors de la suppression: {str(e)}")
            return {
                "status": "error",
                "message": f"Erreur lors de la suppression: {str(e)}"
            }
            
    def list_user_assets(self, user_id: str, limit: int = 50, offset: int = 0) -> Dict:
        """Liste les assets d'un utilisateur"""
        self.logger.info(f"Liste des assets pour l'utilisateur {user_id}")
        
        # Filtrer les assets par utilisateur
        user_assets = []
        for metadata in self.metadata_db.values():
            if metadata.user_id == user_id:
                user_assets.append(metadata)
                
        # Trier par date de téléchargement (les plus récents en premier)
        user_assets.sort(key=lambda x: x.upload_date, reverse=True)
        
        # Appliquer la pagination
        total_count = len(user_assets)
        paginated_assets = user_assets[offset:offset + limit]
        
        # Convertir en format JSON
        assets_list = []
        for metadata in paginated_assets:
            assets_list.append({
                "id": metadata.asset_id,
                "filename": metadata.filename,
                "file_size": metadata.file_size,
                "content_type": metadata.content_type,
                "upload_date": metadata.upload_date,
                "access_url": metadata.access_url,
                "is_public": metadata.is_public
            })
            
        return {
            "status": "success",
            "assets": assets_list,
            "total_count": total_count,
            "limit": limit,
            "offset": offset
        }
        
    def set_asset_public(self, asset_id: str, user_id: str, is_public: bool) -> Dict:
        """Définit si un asset est public ou privé"""
        self.logger.info(f"Modification de l'accès de l'asset {asset_id} pour l'utilisateur {user_id}")
        
        # Vérifier que l'asset existe
        if asset_id not in self.metadata_db:
            return {
                "status": "error",
                "message": "Asset non trouvé"
            }
            
        metadata = self.metadata_db[asset_id]
        
        # Vérifier que l'utilisateur a le droit de modifier cet asset
        if metadata.user_id != user_id:
            return {
                "status": "error",
                "message": "Accès refusé"
            }
            
        try:
            # Mettre à jour les permissions
            if self.storage_service == "aws":
                storage_path = f"assets/{user_id}/{asset_id}/{metadata.filename}"
                acl = 'public-read' if is_public else 'private'
                self.s3_client.put_object_acl(Bucket=self.bucket_name, Key=storage_path, ACL=acl)
            elif self.storage_service == "gcs":
                storage_path = f"assets/{user_id}/{asset_id}/{metadata.filename}"
                bucket = self.gcs_client.bucket(self.bucket_name)
                blob = bucket.blob(storage_path)
                if is_public:
                    blob.make_public()
                else:
                    blob.make_private()
                    
            # Mettre à jour les métadonnées
            metadata.is_public = is_public
            
            # Générer la nouvelle URL d'accès
            if is_public:
                if self.storage_service == "aws":
                    metadata.access_url = f"https://{self.bucket_name}.s3.amazonaws.com/{storage_path}"
                elif self.storage_service == "gcs":
                    bucket = self.gcs_client.bucket(self.bucket_name)
                    blob = bucket.blob(storage_path)
                    metadata.access_url = blob.public_url
            else:
                # Générer une URL signée
                if self.storage_service == "aws":
                    metadata.access_url = self.s3_client.generate_presigned_url(
                        'get_object',
                        Params={'Bucket': self.bucket_name, 'Key': storage_path},
                        ExpiresIn=3600
                    )
                elif self.storage_service == "gcs":
                    bucket = self.gcs_client.bucket(self.bucket_name)
                    blob = bucket.blob(storage_path)
                    metadata.access_url = blob.generate_signed_url(
                        version="v4",
                        expiration=datetime.now() + timedelta(hours=1),
                        method="GET"
                    )
                    
            return {
                "status": "success",
                "message": "Permissions mises à jour avec succès",
                "asset": {
                    "id": metadata.asset_id,
                    "filename": metadata.filename,
                    "is_public": metadata.is_public,
                    "access_url": metadata.access_url
                }
            }
        except Exception as e:
            self.logger.error(f"Erreur lors de la mise à jour des permissions: {str(e)}")
            return {
                "status": "error",
                "message": f"Erreur lors de la mise à jour des permissions: {str(e)}"
            }
            
    def purge_expired_assets(self, older_than_days: int = 30) -> Dict:
        """Purge les assets expirés"""
        self.logger.info("Purge des assets expirés")
        
        from datetime import timedelta
        
        # Calculer la date de référence
        reference_date = datetime.now() - timedelta(days=older_than_days)
        
        # Trouver les assets à purger
        purged_count = 0
        assets_to_purge = []
        
        for asset_id, metadata in self.metadata_db.items():
            upload_date = datetime.fromisoformat(metadata.upload_date)
            if upload_date < reference_date:
                assets_to_purge.append(asset_id)
                
        # Purger les assets
        for asset_id in assets_to_purge:
            metadata = self.metadata_db[asset_id]
            try:
                # Supprimer du stockage
                if self.storage_service == "aws":
                    storage_path = f"assets/{metadata.user_id}/{asset_id}/{metadata.filename}"
                    self.s3_client.delete_object(Bucket=self.bucket_name, Key=storage_path)
                elif self.storage_service == "gcs":
                    storage_path = f"assets/{metadata.user_id}/{asset_id}/{metadata.filename}"
                    bucket = self.gcs_client.bucket(self.bucket_name)
                    blob = bucket.blob(storage_path)
                    blob.delete()
                else:
                    file_path = metadata.access_url.replace("file://", "")
                    if os.path.exists(file_path):
                        os.remove(file_path)
                        
                # Supprimer les métadonnées
                del self.metadata_db[asset_id]
                purged_count += 1
            except Exception as e:
                self.logger.error(f"Erreur lors de la purge de l'asset {asset_id}: {str(e)}")
                
        return {
            "status": "success",
            "message": f"{purged_count} assets purgés",
            "purged_count": purged_count
        }
        
    def get_storage_quota(self, user_id: str) -> Dict:
        """Récupère le quota de stockage pour un utilisateur"""
        self.logger.info(f"Récupération du quota de stockage pour l'utilisateur {user_id}")
        
        # Calculer l'utilisation actuelle
        user_assets = [m for m in self.metadata_db.values() if m.user_id == user_id]
        total_size = sum(m.file_size for m in user_assets)
        
        # Quota par défaut (500 Mo)
        quota_limit = 500 * 1024 * 1024  # 500 Mo en octets
        remaining = quota_limit - total_size
        
        return {
            "status": "success",
            "quota": {
                "used": total_size,
                "limit": quota_limit,
                "remaining": remaining,
                "percentage": (total_size / quota_limit) * 100 if quota_limit > 0 else 0
            }
        }
        
    def run(self) -> Dict:
        """Exécute les tâches de base de l'agent"""
        self.logger.info("Démarrage de l'Agent Gestion du stockage cloud...")
        
        # Vérifier l'état du système
        asset_count = len(self.metadata_db)
        
        return {
            "status": "running",
            "message": "Agent Gestion du stockage cloud opérationnel",
            "asset_count": asset_count,
            "storage_service": self.storage_service,
            "features": [
                "Téléchargement d'assets",
                "Gestion des permissions",
                "Listage des assets",
                "Suppression d'assets",
                "Purge automatique",
                "Quotas de stockage"
            ]
        }

# Point d'entrée pour l'exécution de l'agent
if __name__ == "__main__":
    # Exemple d'utilisation
    agent = AgentCloudStorage()
    
    # Télécharger un asset
    test_content = b"Contenu de test pour l'asset"
    upload_result = agent.upload_asset(
        user_id="user123",
        file_content=test_content,
        filename="test_asset.txt",
        content_type="text/plain",
        is_public=True
    )
    print("Téléchargement:", json.dumps(upload_result, indent=2, ensure_ascii=False))
    
    # Lister les assets
    if upload_result["status"] == "success":
        list_result = agent.list_user_assets("user123")
        print("Liste des assets:", json.dumps(list_result, indent=2, ensure_ascii=False))
        
        # Récupérer l'asset
        asset_id = upload_result["asset_id"]
        get_result = agent.get_asset(asset_id, "user123")
        print("Récupération de l'asset:", json.dumps(get_result, indent=2, ensure_ascii=False))
    
    # Exécuter l'agent
    run_result = agent.run()
    print("État de l'agent:", json.dumps(run_result, indent=2, ensure_ascii=False))