# Configuration des Communications entre Agents

## 1. Architecture de Communication

### API REST
Tous les agents communiquent via des API REST bien définies, avec des contrats d'API standardisés.

### Bus d'Événements
Pour les communications asynchrones, un bus d'événements est utilisé :
- Création d'utilisateur → Notifications aux agents concernés
- Nouvelle livraison → Mise à jour des statistiques
- Génération d'asset → Stockage et notification

### Base de Données Partagée
Certains agents partagent une base de données commune pour l'accès aux données persistantes :
- Agent "Utilisateur & Authentification" (utilisateurs)
- Agent "Gestion des Livraisons" (livraisons)
- Agent "Statistiques & Dashboard" (statistiques)
- Agent "Marketing Asset" (assets)

## 2. Contrats d'API

### Service Utilisateur
```
POST /api/users/register
{
  "name": "string",
  "email": "string",
  "password": "string",
  "ville": "string",
  "capital": "string",
  "transport": "string",
  "quartiers": "string"
}

POST /api/users/login
{
  "email": "string",
  "password": "string"
}

GET /api/users/profile
Authorization: Bearer {token}

PUT /api/users/profile
Authorization: Bearer {token}
{
  "name": "string",
  "ville": "string",
  "capital": "string",
  "transport": "string",
  "quartiers": "string"
}
```

### Service Livraisons
```
POST /api/deliveries
Authorization: Bearer {token}
{
  "client": "string",
  "revenue": "number",
  "cost": "number",
  "notes": "string"
}

GET /api/deliveries
Authorization: Bearer {token}
Query: status, limit, offset

PUT /api/deliveries/{id}
Authorization: Bearer {token}
{
  "client": "string",
  "revenue": "number",
  "cost": "number",
  "status": "string",
  "notes": "string"
}

DELETE /api/deliveries/{id}
Authorization: Bearer {token}
```

### Service Statistiques
```
GET /api/statistics/dashboard
Authorization: Bearer {token}

GET /api/statistics/deliveries
Authorization: Bearer {token}
Query: days

POST /api/statistics/collect
Authorization: Bearer {token}
{
  "metric": "string",
  "value": "number",
  "category": "string"
}
```

### Service Stockage
```
POST /api/storage/upload
Authorization: Bearer {token}
Content-Type: multipart/form-data

GET /api/storage/assets
Authorization: Bearer {token}
Query: limit, offset

GET /api/storage/assets/{id}
Authorization: Bearer {token}

DELETE /api/storage/assets/{id}
Authorization: Bearer {token}
```

## 3. Configuration des Services

### Fichier de Configuration (.env)
```
# Configuration de base
API_KEY=votre_cle_api_google_gemini
JWT_SECRET_KEY=votre_cle_secrete_jwt
DATABASE_URL=postgresql://user:password@localhost:5432/business_express

# Configuration du stockage cloud
AWS_ACCESS_KEY_ID=votre_cle_aws
AWS_SECRET_ACCESS_KEY=votre_secret_aws
AWS_REGION=us-east-1
S3_BUCKET_NAME=business-express-assets

# Ou pour Google Cloud Storage
GOOGLE_APPLICATION_CREDENTIALS=chemin/vers/credentials.json
GCS_BUCKET_NAME=business-express-assets

# Configuration de l'IA
GEMINI_API_KEY=votre_cle_api_gemini
```

## 4. Middleware de Communication

### Authentification
Tous les appels API entre agents sont authentifiés via JWT tokens.

### Validation des Données
Tous les échanges de données sont validés selon des schémas prédéfinis.

### Gestion des Erreurs
Système de gestion d'erreurs uniforme avec codes d'erreur standardisés.

## 5. Flux de Données Principaux

### Inscription Utilisateur
1. Agent "Utilisateur & Authentification" → Création du compte
2. Notification aux autres agents via bus d'événements
3. Initialisation des services pour l'utilisateur

### Génération de Business Plan
1. Agent "Utilisateur & Authentification" → Fournit les données utilisateur
2. Agent "Générateur IA Business" → Génère le plan
3. Agent "Marketing Asset" → Crée les assets marketing
4. Agent "Gestion du stockage cloud" → Stocke les assets
5. Agent "Support/FAQ IA & Messages contextuels" → Envoie les notifications

### Création de Livraison
1. Agent "Utilisateur & Authentification" → Authentifie l'utilisateur
2. Agent "Gestion des Livraisons" → Crée la livraison
3. Agent "Statistiques & Dashboard" → Met à jour les statistiques
4. Agent "Support/FAQ IA & Messages contextuels" → Envoie les notifications

### Génération d'Alertes
1. Agent "Statistiques & Dashboard" → Détecte des tendances
2. Agent "Automatisation & Cron" → Planifie les alertes
3. Agent "Support/FAQ IA & Messages contextuels" → Envoie les alertes