
import { GoogleGenAI } from "@google/genai";
import type { UserInput } from '../types';

const API_KEY = process.env.API_KEY;

if (!API_KEY) {
  throw new Error("API_KEY environment variable not set");
}

const ai = new GoogleGenAI({ apiKey: API_KEY });

const generatePrompt = (userInput: UserInput): string => {
  return `
    Tu es l'assistant IA personnel d’un entrepreneur africain qui veut créer un mini-business de livraison locale.
    Génère un plan d'action complet, ultra-détaillé et 100% actionnable en français basé sur les informations suivantes:
    - Ville: ${userInput.ville}
    - Capital disponible: ${userInput.capital} FCFA
    - Moyen de transport: ${userInput.transport}
    - Quartiers/marchés ciblés: ${userInput.quartiers}
    - Expérience: ${userInput.experience || 'Non spécifiée'}
    - Objectifs: ${userInput.objectifs || 'Non spécifiés'}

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
    Un tableau Markdown précis des achats initiaux, avec des suggestions de fournisseurs locaux à ${userInput.ville} et les prix estimés en FCFA.
    | Article | Fournisseur Suggéré (Local) | Prix Estimé (FCFA) |
    |---|---|---|
    | Sac de livraison isotherme | Marché de... / Boutique... | ... |
    | Kit de réparation ${userInput.transport} | Vendeur de rue à... | ... |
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
    Un post un peu plus détaillé pour une page Facebook, ciblant les résidents de ${userInput.quartiers}.
    ### Pitch Audio (Script)
    Un script de 30 secondes pour un démarchage vocal (ex: appeler un restaurateur).
    ### Scénario Vidéo (TikTok/Reels)
    Un storyboard simple en 3 scènes pour une vidéo très courte.

    ## 4. Guide Terrain
    ### Astuces Locales pour ${userInput.ville}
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
    Idées concrètes pour recruter un partenaire, acheter un second ${userInput.transport}, ou proposer des offres croisées avec des commerces locaux.
    ### Intégrations Techniques
    Conseils simples pour utiliser WhatsApp Business, et accepter les paiements Mobile Money (Orange Money, Wave, etc.).
    `;
};

export const generatePlan = async (userInput: UserInput): Promise<string> => {
  try {
    const response = await ai.models.generateContent({
      model: 'gemini-2.5-flash',
      contents: generatePrompt(userInput),
    });
    return response.text;
  } catch (error) {
    console.error("Error calling Gemini API:", error);
    throw new Error("La génération du plan a échoué. Veuillez vérifier votre clé API et réessayer.");
  }
};
