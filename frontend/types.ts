
export interface UserInput {
  ville: string;
  capital: string;
  transport: 'vélo' | 'moto' | 'à pied';
  quartiers: string;
  experience?: string;
  objectifs?: string;
}

export interface ParsedPlan {
  [key: string]: string;
}

export interface DeliveryLog {
  id: number;
  date: string;
  client: string;
  revenue: number;
  cost: number;
  profit: number;
}
