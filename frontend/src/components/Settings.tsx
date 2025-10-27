import { useState, useEffect } from 'react';
import axios from 'axios';

interface Settings {
  currency: string;
  default_validity: string;
  default_payment_terms: string;
  default_tax_pct: number;
  default_discount_pct: number;
  company_name: string;
  signature_label: string;
  address: string;
  gst_number: string;
  phone: string;
  email: string;
  website: string;
}

const Settings = () => {
  const [settings, setSettings] = useState<Settings>({
    currency: '₹',
    default_validity: '30 Days',
    default_payment_terms: '100% Advance',
    default_tax_pct: 0.0,
    default_discount_pct: 0.0,
    company_name: 'Lavanya Emart',
    signature_label: 'Authorized Signatory',
    address: '',
    gst_number: '',
    phone: '',
    email: '',
    website: '',
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    const fetchSettings = async () => {
      try {
        const response = await axios.get('http://localhost:8000/settings');
        setSettings(response.data);
      } catch (error) {
        console.error('Error fetching settings:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchSettings();
  }, []);

  const handleChange = (field: keyof Settings, value: string | number) => {
    setSettings({ ...settings, [field]: value });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await axios.put('http://localhost:8000/settings', settings);
      alert('Settings saved successfully');
    } catch (error) {
      alert('Error saving settings');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <div>Loading...</div>;

  return (
    <div className="max-w-4xl mx-auto">
      <h2 className="text-2xl font-semibold mb-6">Application Settings</h2>
      <form onSubmit={handleSubmit} className="bg-white shadow rounded p-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h3 className="text-lg font-medium mb-4">General</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-1">Currency Symbol</label>
                <input
                  type="text"
                  value={settings.currency}
                  onChange={(e) => handleChange('currency', e.target.value)}
                  className="w-full p-2 border rounded"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Default Validity</label>
                <input
                  type="text"
                  value={settings.default_validity}
                  onChange={(e) => handleChange('default_validity', e.target.value)}
                  className="w-full p-2 border rounded"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Default Payment Terms</label>
                <input
                  type="text"
                  value={settings.default_payment_terms}
                  onChange={(e) => handleChange('default_payment_terms', e.target.value)}
                  className="w-full p-2 border rounded"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Default Tax %</label>
                <input
                  type="number"
                  step="0.1"
                  value={settings.default_tax_pct}
                  onChange={(e) => handleChange('default_tax_pct', parseFloat(e.target.value) || 0)}
                  className="w-full p-2 border rounded"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Default Discount %</label>
                <input
                  type="number"
                  step="0.1"
                  value={settings.default_discount_pct}
                  onChange={(e) => handleChange('default_discount_pct', parseFloat(e.target.value) || 0)}
                  className="w-full p-2 border rounded"
                />
              </div>
            </div>
          </div>
          <div>
            <h3 className="text-lg font-medium mb-4">Company Details</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-1">Company Name</label>
                <input
                  type="text"
                  value={settings.company_name}
                  onChange={(e) => handleChange('company_name', e.target.value)}
                  className="w-full p-2 border rounded"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Signature Label</label>
                <input
                  type="text"
                  value={settings.signature_label}
                  onChange={(e) => handleChange('signature_label', e.target.value)}
                  className="w-full p-2 border rounded"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Address</label>
                <textarea
                  value={settings.address}
                  onChange={(e) => handleChange('address', e.target.value)}
                  className="w-full p-2 border rounded h-24"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">GST Number</label>
                <input
                  type="text"
                  value={settings.gst_number}
                  onChange={(e) => handleChange('gst_number', e.target.value)}
                  className="w-full p-2 border rounded"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Phone</label>
                <input
                  type="text"
                  value={settings.phone}
                  onChange={(e) => handleChange('phone', e.target.value)}
                  className="w-full p-2 border rounded"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Email</label>
                <input
                  type="email"
                  value={settings.email}
                  onChange={(e) => handleChange('email', e.target.value)}
                  className="w-full p-2 border rounded"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Website</label>
                <input
                  type="url"
                  value={settings.website}
                  onChange={(e) => handleChange('website', e.target.value)}
                  className="w-full p-2 border rounded"
                />
              </div>
            </div>
          </div>
        </div>
        <button
          type="submit"
          disabled={saving}
          className="mt-6 bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 disabled:opacity-50"
        >
          {saving ? 'Saving...' : 'Save Settings'}
        </button>
      </form>
    </div>
  );
};

export default Settings;
