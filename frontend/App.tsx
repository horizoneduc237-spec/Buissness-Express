
import React, { useState, useCallback, useMemo } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import type { UserInput, ParsedPlan } from './types';
import { generatePlan } from './services/geminiService';
import { DailyTracker } from './components/DailyTracker';
import { 
  BusinessPlanIcon, 
  DailyTrackerIcon, 
  FieldGuideIcon, 
  GrowthIcon, 
  LoadingIcon, 
  MarketingIcon, 
  OpportunityIcon 
} from './components/icons';

// Define a type for our navigation items
type NavItem = {
  key: string;
  label: string;
  icon: React.FC<{ className?: string }>;
};

// Define navigation items constant
const NAV_ITEMS: NavItem[] = [
  { key: '1. Opportunités Locales', label: 'Opportunités', icon: OpportunityIcon },
  { key: '2. Business Plan Détaillé', label: 'Business Plan', icon: BusinessPlanIcon },
  { key: '3. Pack Marketing Instantané', label: 'Marketing', icon: MarketingIcon },
  { key: '4. Guide Terrain', label: 'Guide Terrain', icon: FieldGuideIcon },
  { key: '6. Suivi Quotidien', label: 'Suivi Quotidien', icon: DailyTrackerIcon }, // Special key for client-side component
  { key: '5. Croissance et Évolution', label: 'Croissance', icon: GrowthIcon },
];


const UserInputForm: React.FC<{ onSubmit: (data: UserInput) => void; isLoading: boolean }> = ({ onSubmit, isLoading }) => {
    const [formData, setFormData] = useState<UserInput>({
        ville: 'Abidjan',
        capital: '30000',
        transport: 'vélo',
        quartiers: 'Cocody, Plateau',
        experience: 'Débutant',
        objectifs: 'Avoir mon propre service de livraison rentable rapidement'
    });

    const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
        const { name, value } = e.target;
        setFormData(prev => ({ ...prev, [name]: value }));
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onSubmit(formData);
    };

    return (
        <div className="min-h-screen bg-gray-900 text-white flex items-center justify-center p-4" style={{backgroundImage: "url('https://picsum.photos/1600/900?grayscale&blur=2')", backgroundSize: 'cover', backgroundPosition: 'center'}}>
            <div className="absolute inset-0 bg-black bg-opacity-60"></div>
            <div className="relative z-10 w-full max-w-2xl bg-gray-800 bg-opacity-80 backdrop-blur-sm p-8 rounded-2xl shadow-2xl border border-gray-700">
                <h1 className="text-4xl font-bold text-center mb-2">Assistant Entrepreneur Africain</h1>
                <p className="text-center text-gray-300 mb-8">Lancez votre business de livraison locale. Entrez vos informations pour générer un plan d'action sur-mesure.</p>
                
                <form onSubmit={handleSubmit} className="space-y-6">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div>
                            <label htmlFor="ville" className="block text-sm font-medium text-gray-300">Ville / Localisation</label>
                            <input type="text" name="ville" id="ville" value={formData.ville} onChange={handleChange} className="mt-1 block w-full bg-gray-700 border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-white" required />
                        </div>
                        <div>
                            <label htmlFor="capital" className="block text-sm font-medium text-gray-300">Capital disponible (FCFA)</label>
                            <input type="number" name="capital" id="capital" value={formData.capital} onChange={handleChange} className="mt-1 block w-full bg-gray-700 border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-white" required />
                        </div>
                    </div>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                         <div>
                            <label htmlFor="transport" className="block text-sm font-medium text-gray-300">Moyen de transport</label>
                            <select name="transport" id="transport" value={formData.transport} onChange={handleChange} className="mt-1 block w-full bg-gray-700 border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-white" required>
                                <option value="vélo">Vélo</option>
                                <option value="moto">Moto</option>
                                <option value="à pied">À pied</option>
                            </select>
                        </div>
                        <div>
                            <label htmlFor="quartiers" className="block text-sm font-medium text-gray-300">Quartiers / Marchés ciblés</label>
                            <input type="text" name="quartiers" id="quartiers" value={formData.quartiers} onChange={handleChange} className="mt-1 block w-full bg-gray-700 border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-white" required />
                        </div>
                    </div>
                    
                    <div>
                        <label htmlFor="objectifs" className="block text-sm font-medium text-gray-300">Vos objectifs / rêves (optionnel)</label>
                        <textarea name="objectifs" id="objectifs" value={formData.objectifs} onChange={handleChange} rows={3} className="mt-1 block w-full bg-gray-700 border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 text-white"></textarea>
                    </div>

                    <div>
                        <button type="submit" disabled={isLoading} className="w-full flex justify-center py-3 px-4 border border-transparent rounded-md shadow-sm text-lg font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:bg-blue-400 disabled:cursor-not-allowed transition duration-300">
                            {isLoading ? <><LoadingIcon />Génération en cours...</> : "Générer mon plan d'action"}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

const App: React.FC = () => {
    const [userInput, setUserInput] = useState<UserInput | null>(null);
    const [plan, setPlan] = useState<ParsedPlan | null>(null);
    const [isLoading, setIsLoading] = useState<boolean>(false);
    const [error, setError] = useState<string | null>(null);
    const [activeSection, setActiveSection] = useState<string>(NAV_ITEMS[0].key);

    const parseGeneratedText = (text: string): ParsedPlan => {
        const sections = text.split(/^##\s/m).filter(s => s.trim() !== '');
        const parsed: ParsedPlan = {};
        for (const section of sections) {
            const lines = section.split('\n');
            const title = lines[0].trim();
            const content = lines.slice(1).join('\n');
            parsed[title] = content;
        }
        return parsed;
    };
    
    const handleFormSubmit = useCallback(async (data: UserInput) => {
        setIsLoading(true);
        setError(null);
        setPlan(null);
        setUserInput(data);
        try {
            const generatedText = await generatePlan(data);
            const parsedPlan = parseGeneratedText(generatedText);
            setPlan(parsedPlan);
        } catch (err: any) {
            setError(err.message || 'An unknown error occurred.');
        } finally {
            setIsLoading(false);
        }
    }, []);

    const activeContent = useMemo(() => {
        if (!plan) return null;
        if (activeSection === '6. Suivi Quotidien') {
            return <DailyTracker />;
        }
        return plan[activeSection];
    }, [activeSection, plan]);


    if (!userInput || !plan) {
        return <UserInputForm onSubmit={handleFormSubmit} isLoading={isLoading} />;
    }
    
    if (error) {
       return <div className="min-h-screen bg-red-100 flex flex-col items-center justify-center p-4">
            <h2 className="text-2xl font-bold text-red-800 mb-4">Une erreur est survenue</h2>
            <p className="text-red-700 text-center mb-6">{error}</p>
            <button onClick={() => { setUserInput(null); setError(null); }} className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700">Réessayer</button>
        </div>
    }

    return (
        <div className="min-h-screen bg-gray-100">
            <div className="md:flex">
                <aside className="w-full md:w-64 bg-gray-800 text-white">
                    <div className="p-4">
                       <h2 className="text-xl font-bold">Votre Plan d'Action</h2>
                       <p className="text-sm text-gray-400">{userInput.ville}</p>
                    </div>
                    <nav className="mt-4">
                       {NAV_ITEMS.map(({ key, label, icon: Icon }) => (
                            <button
                                key={key}
                                onClick={() => setActiveSection(key)}
                                className={`w-full text-left flex items-center py-3 px-4 transition duration-200 ${activeSection === key ? 'bg-blue-600' : 'hover:bg-gray-700'}`}
                            >
                                <Icon className="h-5 w-5 mr-3" />
                                <span>{label}</span>
                            </button>
                       ))}
                    </nav>
                     <div className="p-4 mt-4">
                        <button onClick={() => { setUserInput(null); setPlan(null); }} className="w-full text-center px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-500 transition duration-300">
                           Nouveau Plan
                        </button>
                    </div>
                </aside>

                <main className="flex-1 p-4 sm:p-6 lg:p-8">
                    <h1 className="text-3xl font-bold text-gray-900 mb-4">{activeSection}</h1>
                    <div className="prose prose-lg max-w-none prose-headings:text-gray-800 prose-a:text-blue-600 prose-strong:text-gray-900 prose-blockquote:border-l-blue-500 prose-table:w-full prose-thead:bg-gray-200 prose-th:p-2 prose-td:p-2 prose-td:border prose-tr:border">
                       {typeof activeContent === 'string' ? <ReactMarkdown remarkPlugins={[remarkGfm]}>{activeContent}</ReactMarkdown> : activeContent}
                    </div>
                </main>
            </div>
        </div>
    );
};

export default App;

