# Business Express

Business Express est une application de gestion de business express qui permet aux entrepreneurs africains de créer et gérer leur business de livraison locale. L'application fournit des outils pour générer des plans d'action, suivre les livraisons, gérer les clients et optimiser les opérations.

## Architecture Multi-Agents

Le projet Business Express est structuré autour d'agents spécialisés, chacun responsable d'un domaine métier ou technique spécifique. Cette architecture permet une parallélisation des tâches, une expertise dédiée par module et une performance maximale en développement et en exécution.

### Agents Spécialisés

1. **Agent "Architecte"**
   - Supervise la cohérence de l'architecture globale, de la sécurité, du déploiement, de la documentation technique, et gère la coordination inter-agents.

2. **Agent "Générateur IA Business"**
   - Génère/affine les prompts Gemini, orchestre la production de business plans, simulations ROI, analyses de marché, synthèses contextuelles ultra-locales.

3. **Agent "Marketing Asset"**
   - Gère la génération, le stockage et la publication de tous les assets marketing (flyers, visuels, scripts audio, vidéos courtes).

4. **Agent "Utilisateur & Authentification"**
   - Prend en charge l'inscription, l'authentification, la gestion de session, la récupération/modification du profil, et la gestion sécurisée des rôles (utilisateur/admin).

5. **Agent "Gestion des Livraisons"**
   - Centralise la création, le suivi, l'édition, l'archivage des livraisons.

6. **Agent "Statistiques & Dashboard"**
   - Regroupe, calcule puis expose toutes les statistiques temps réel : total courses, revenus, clients uniques, ROI, progression, alertes opportunités.

7. **Agent "Gestion du stockage cloud"**
   - Pilote l'upload, l'accès, la purge/archivage, les droits d'accès sur AWS S3/Google Cloud Storage pour tous les assets générés ou uploadés.

8. **Agent "Support/FAQ IA & Messages contextuels"**
   - Répond aux questions récurrentes, propose des conseils, notifie des alertes (marché, sécurité, opportunités business), tout en s'adaptant au niveau de l'utilisateur.

9. **Agent "Automatisation & Cron"**
   - Automatise les purges périodiques d'assets, les alertes, l'expiration des sessions, la génération d'offres promotionnelles cycliques.

10. **Agent "Documentation & QA"**
   - Produit, met à jour la documentation technique/fonctionnelle et pilote la couverture des tests automatiques (unitaires, intégration, e2e).

## Structure du Projet

```
business-express/
├── backend/
│   ├── src/
│   │   ├── controllers/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── middleware/
│   │   ├── utils/
│   │   └── config/
│   ├── prisma/
│   ├── package.json
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── App.tsx
│   │   └── index.tsx
│   ├── public/
│   ├── package.json
│   └── tsconfig.json
├── documentation/
└── README.md
```

## Technologies

- **Backend**: Node.js, Express, TypeScript, Prisma, PostgreSQL
- **Frontend**: React, TypeScript, Vite
- **IA**: Google Gemini API
- **Cloud**: AWS S3 / Google Cloud Storage
- **Authentification**: JWT

## Installation

### Backend
```bash
cd backend
npm install
npm run dev
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## License

MIT