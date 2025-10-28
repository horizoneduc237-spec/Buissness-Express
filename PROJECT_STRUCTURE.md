# Structure du Projet Business Express

Cette structure vise à séparer clairement le frontend du backend pour faciliter le développement et la maintenance de l'application.

## Structure Actuelle (Frontend uniquement)
```
assistant-entrepreneur-africain/
├── App.tsx
├── index.html
├── index.tsx
├── metadata.json
├── package.json
├── README.md
├── tsconfig.json
├── types.ts
├── vite.config.ts
├── components/
│   ├── DailyTracker.tsx
│   └── icons.tsx
├── prd/
│   ├── (fichiers de spécifications)
└── services/
    └── geminiService.ts
```

## Structure Proposée (Frontend + Backend séparés)
```
business-express/
├── backend/
│   ├── src/
│   │   ├── controllers/
│   │   │   ├── userController.ts
│   │   │   ├── deliveryController.ts
│   │   │   ├── marketingController.ts
│   │   │   └── assetController.ts
│   │   ├── models/
│   │   │   ├── User.ts
│   │   │   ├── Delivery.ts
│   │   │   ├── Asset.ts
│   │   │   └── BusinessPlan.ts
│   │   ├── routes/
│   │   │   ├── userRoutes.ts
│   │   │   ├── deliveryRoutes.ts
│   │   │   ├── marketingRoutes.ts
│   │   │   └── assetRoutes.ts
│   │   ├── services/
│   │   │   ├── geminiService.ts
│   │   │   ├── authService.ts
│   │   │   └── storageService.ts
│   │   ├── middleware/
│   │   │   ├── auth.ts
│   │   │   └── upload.ts
│   │   ├── utils/
│   │   │   ├── validators.ts
│   │   │   └── mailer.ts
│   │   ├── config/
│   │   │   └── database.ts
│   │   ├── app.ts
│   │   └── server.ts
│   ├── prisma/
│   │   └── schema.prisma
│   ├── package.json
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── DailyTracker.tsx
│   │   │   └── icons.tsx
│   │   ├── pages/
│   │   │   ├── Home.tsx
│   │   │   ├── Login.tsx
│   │   │   ├── Register.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   └── Profile.tsx
│   │   ├── services/
│   │   │   └── api.ts
│   │   ├── App.tsx
│   │   ├── index.tsx
│   │   └── types.ts
│   ├── public/
│   │   └── (fichiers statiques)
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── documentation/
│   └── (documents de spécifications)
├── README.md
└── .gitignore
```

## Justification de la Structure

1. **Séparation des préoccupations** : Le backend et le frontend sont complètement séparés, ce qui permet un développement indépendant et une meilleure organisation du code.

2. **Backend (Node.js/Express)** :
   - `controllers/` : Gère la logique métier de l'application
   - `models/` : Définit les schémas de données et les interactions avec la base de données
   - `routes/` : Définit les points d'API de l'application
   - `services/` : Contient les services métier comme l'authentification, l'intégration avec l'IA et le stockage
   - `middleware/` : Gère l'authentification, le traitement des fichiers, etc.
   - `utils/` : Fonctions utilitaires comme les validateurs et l'envoi d'emails
   - `config/` : Configuration de la base de données et autres paramètres
   - `prisma/` : Schéma de base de données Prisma

3. **Frontend (React/TypeScript)** :
   - `components/` : Composants réutilisables de l'interface utilisateur
   - `pages/` : Pages principales de l'application
   - `services/` : Services pour communiquer avec le backend

4. **Documentation** : Les fichiers de spécifications sont déplacés dans un dossier dédié pour une meilleure organisation.

Cette structure permet une évolution plus facile du projet, facilite le travail d'équipe et respecte les bonnes pratiques de développement logiciel.