
import React, { useState, useMemo } from 'react';
import type { DeliveryLog } from '../types';

export const DailyTracker: React.FC = () => {
  const [logs, setLogs] = useState<DeliveryLog[]>([]);
  const [newLog, setNewLog] = useState({ client: '', revenue: '', cost: '' });

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setNewLog(prev => ({ ...prev, [name]: value }));
  };

  const addLog = () => {
    const revenue = parseFloat(newLog.revenue);
    const cost = parseFloat(newLog.cost);
    if (newLog.client && !isNaN(revenue) && !isNaN(cost)) {
      const newEntry: DeliveryLog = {
        id: Date.now(),
        date: new Date().toLocaleDateString('fr-FR'),
        client: newLog.client,
        revenue,
        cost,
        profit: revenue - cost,
      };
      setLogs(prev => [newEntry, ...prev]);
      setNewLog({ client: '', revenue: '', cost: '' });
    }
  };

  const totals = useMemo(() => {
    return logs.reduce((acc, log) => {
      acc.revenue += log.revenue;
      acc.cost += log.cost;
      acc.profit += log.profit;
      return acc;
    }, { revenue: 0, cost: 0, profit: 0 });
  }, [logs]);

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <h3 className="text-2xl font-bold text-gray-800 mb-4">Suivi Quotidien des Livraisons</h3>
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-4">
        <input
          type="text"
          name="client"
          value={newLog.client}
          onChange={handleInputChange}
          placeholder="Nom du client ou commande"
          className="p-2 border rounded-md focus:ring-2 focus:ring-blue-500"
        />
        <input
          type="number"
          name="revenue"
          value={newLog.revenue}
          onChange={handleInputChange}
          placeholder="Revenu (FCFA)"
          className="p-2 border rounded-md focus:ring-2 focus:ring-blue-500"
        />
        <input
          type="number"
          name="cost"
          value={newLog.cost}
          onChange={handleInputChange}
          placeholder="Coût (FCFA)"
          className="p-2 border rounded-md focus:ring-2 focus:ring-blue-500"
        />
        <button
          onClick={addLog}
          className="bg-blue-600 text-white font-semibold py-2 px-4 rounded-md hover:bg-blue-700 transition duration-300"
        >
          Ajouter
        </button>
      </div>
      
      <div className="overflow-x-auto">
        <table className="min-w-full bg-white border">
          <thead className="bg-gray-100">
            <tr>
              <th className="py-2 px-4 border-b text-left">Date</th>
              <th className="py-2 px-4 border-b text-left">Client/Commande</th>
              <th className="py-2 px-4 border-b text-right">Revenu</th>
              <th className="py-2 px-4 border-b text-right">Coût</th>
              <th className="py-2 px-4 border-b text-right">Bénéfice</th>
            </tr>
          </thead>
          <tbody>
            {logs.map(log => (
              <tr key={log.id} className="hover:bg-gray-50">
                <td className="py-2 px-4 border-b">{log.date}</td>
                <td className="py-2 px-4 border-b">{log.client}</td>
                <td className="py-2 px-4 border-b text-right text-green-600">{log.revenue.toLocaleString('fr-FR')} FCFA</td>
                <td className="py-2 px-4 border-b text-right text-red-600">{log.cost.toLocaleString('fr-FR')} FCFA</td>
                <td className="py-2 px-4 border-b text-right font-bold">{log.profit.toLocaleString('fr-FR')} FCFA</td>
              </tr>
            ))}
          </tbody>
           <tfoot className="bg-gray-200 font-bold">
            <tr>
              <td colSpan={2} className="py-2 px-4 text-right">Total</td>
              <td className="py-2 px-4 text-right text-green-700">{totals.revenue.toLocaleString('fr-FR')} FCFA</td>
              <td className="py-2 px-4 text-right text-red-700">{totals.cost.toLocaleString('fr-FR')} FCFA</td>
              <td className="py-2 px-4 text-right">{totals.profit.toLocaleString('fr-FR')} FCFA</td>
            </tr>
          </tfoot>
        </table>
      </div>
       {logs.length === 0 && <p className="text-center text-gray-500 mt-4">Aucune livraison enregistrée pour le moment.</p>}
    </div>
  );
};
