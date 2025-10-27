import { useState, useEffect } from 'react';
import axios from 'axios';

interface Quotation {
  id: number;
  qtn_no: string;
  date: string;
  customer: string;
  grand_total: number;
  created: string;
}

const History = () => {
  const [quotations, setQuotations] = useState<Quotation[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchQuotations = async () => {
      try {
        const response = await axios.get('http://localhost:8000/quotations');
        setQuotations(response.data);
      } catch (error) {
        console.error('Error fetching quotations:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchQuotations();
  }, []);

  if (loading) return <div>Loading...</div>;

  return (
    <div className="max-w-4xl mx-auto">
      <h2 className="text-2xl font-semibold mb-6">Recent Quotations</h2>
      <div className="bg-white shadow rounded overflow-x-auto">
        <table className="w-full">
          <thead className="bg-gray-50">
            <tr>
              <th className="p-4 text-left">ID</th>
              <th className="p-4 text-left">QTN No</th>
              <th className="p-4 text-left">Date</th>
              <th className="p-4 text-left">Customer</th>
              <th className="p-4 text-left">Grand Total</th>
              <th className="p-4 text-left">Created</th>
            </tr>
          </thead>
          <tbody>
            {quotations.map((q) => (
              <tr key={q.id} className="border-t">
                <td className="p-4">{q.id}</td>
                <td className="p-4">{q.qtn_no}</td>
                <td className="p-4">{q.date}</td>
                <td className="p-4">{q.customer}</td>
                <td className="p-4">₹{q.grand_total.toFixed(2)}</td>
                <td className="p-4">{q.created}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default History;
