import { useState } from 'react';
import axios from 'axios';

const NewQuotation = () => {
  const [customerName, setCustomerName] = useState('');
  const [customerAddress, setCustomerAddress] = useState('');
  const [customerContact, setCustomerContact] = useState('');
  const [quotationNo, setQuotationNo] = useState('');
  const [date, setDate] = useState(new Date().toISOString().split('T')[0]);
  const [validity, setValidity] = useState('30 Days');
  const [paymentTerms, setPaymentTerms] = useState('100% Advance');
  const [refNo, setRefNo] = useState('');
  const [items, setItems] = useState([{ item: '', description: '', hsn_sac: '', rate: 0, qty: 0, unit: 'Nos' }]);
  const [taxPct, setTaxPct] = useState(0.0);
  const [discountPct, setDiscountPct] = useState(0.0);
  const [loading, setLoading] = useState(false);

  const addItem = () => {
    setItems([...items, { item: '', description: '', hsn_sac: '', rate: 0, qty: 0, unit: 'Nos' }]);
  };

  const updateItem = (index: number, field: string, value: any) => {
    const newItems = [...items];
    newItems[index] = { ...newItems[index], [field]: value };
    setItems(newItems);
  };

  const removeItem = (index: number) => {
    setItems(items.filter((_, i) => i !== index));
  };

  const calculateTotals = () => {
    const filtered = items.filter(item => item.item.trim());
    const subTotal = filtered.reduce((sum, item) => sum + (item.rate * item.qty), 0);
    const discountAmount = subTotal * (discountPct / 100);
    const taxable = subTotal - discountAmount;
    const taxAmount = taxable * (taxPct / 100);
    const grandTotal = taxable + taxAmount;
    return { subTotal, discountAmount, taxAmount, grandTotal, filtered };
  };

  const handleSubmit = async () => {
    if (!customerName || !quotationNo) {
      alert('Customer Name and Quotation No are required');
      return;
    }
    const { subTotal, discountAmount, taxAmount, grandTotal, filtered } = calculateTotals();
    if (!filtered.length) {
      alert('Add at least one item');
      return;
    }

    const payload = {
      qtn_no: quotationNo,
      qtn_date: date,
      validity,
      payment_terms: paymentTerms,
      ref_no: refNo || null,
      customer_name: customerName,
      customer_address: customerAddress,
      customer_contact: customerContact,
      items: filtered,
      sub_total: subTotal,
      tax_pct: taxPct,
      tax_amount: taxAmount,
      discount_pct: discountPct,
      discount_amount: discountAmount,
      grand_total: grandTotal,
      amount_in_words: 'Auto-generated amount in words', // Placeholder
    };

    setLoading(true);
    try {
      const response = await axios.post('http://localhost:8000/quotations', payload);
      alert(`Quotation saved with ID: ${response.data.id}`);
      // Reset form
      setCustomerName('');
      setCustomerAddress('');
      setCustomerContact('');
      setQuotationNo('');
      setItems([{ item: '', description: '', hsn_sac: '', rate: 0, qty: 0, unit: 'Nos' }]);
    } catch (error) {
      alert('Error saving quotation');
    } finally {
      setLoading(false);
    }
  };

  const { subTotal, discountAmount, taxAmount, grandTotal } = calculateTotals();

  return (
    <div className="max-w-4xl mx-auto">
      <h2 className="text-2xl font-semibold mb-6">New Quotation</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
        <div>
          <h3 className="text-lg font-medium mb-4">Customer Details</h3>
          <div className="space-y-4">
            <input
              type="text"
              placeholder="Customer Name *"
              value={customerName}
              onChange={(e) => setCustomerName(e.target.value)}
              className="w-full p-2 border rounded"
            />
            <textarea
              placeholder="Address"
              value={customerAddress}
              onChange={(e) => setCustomerAddress(e.target.value)}
              className="w-full p-2 border rounded h-24"
            />
            <input
              type="text"
              placeholder="Contact"
              value={customerContact}
              onChange={(e) => setCustomerContact(e.target.value)}
              className="w-full p-2 border rounded"
            />
          </div>
        </div>
        <div>
          <h3 className="text-lg font-medium mb-4">Quote Meta</h3>
          <div className="space-y-4">
            <input
              type="text"
              placeholder="Quotation No *"
              value={quotationNo}
              onChange={(e) => setQuotationNo(e.target.value)}
              className="w-full p-2 border rounded"
            />
            <input
              type="date"
              value={date}
              onChange={(e) => setDate(e.target.value)}
              className="w-full p-2 border rounded"
            />
            <input
              type="text"
              placeholder="Validity"
              value={validity}
              onChange={(e) => setValidity(e.target.value)}
              className="w-full p-2 border rounded"
            />
            <input
              type="text"
              placeholder="Payment Terms"
              value={paymentTerms}
              onChange={(e) => setPaymentTerms(e.target.value)}
              className="w-full p-2 border rounded"
            />
            <input
              type="text"
              placeholder="Reference/PO Number (optional)"
              value={refNo}
              onChange={(e) => setRefNo(e.target.value)}
              className="w-full p-2 border rounded"
            />
          </div>
        </div>
      </div>
      <div className="mb-6">
        <h3 className="text-lg font-medium mb-4">Line Items</h3>
        <div className="overflow-x-auto">
          <table className="w-full border-collapse border border-gray-300">
            <thead>
              <tr className="bg-gray-100">
                <th className="border border-gray-300 p-2">Item</th>
                <th className="border border-gray-300 p-2">Description</th>
                <th className="border border-gray-300 p-2">HSN/SAC</th>
                <th className="border border-gray-300 p-2">Rate</th>
                <th className="border border-gray-300 p-2">Qty</th>
                <th className="border border-gray-300 p-2">Unit</th>
                <th className="border border-gray-300 p-2">Total</th>
                <th className="border border-gray-300 p-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item, index) => (
                <tr key={index}>
                  <td className="border border-gray-300 p-2">
                    <input
                      type="text"
                      value={item.item}
                      onChange={(e) => updateItem(index, 'item', e.target.value)}
                      className="w-full p-1 border rounded"
                    />
                  </td>
                  <td className="border border-gray-300 p-2">
                    <input
                      type="text"
                      value={item.description}
                      onChange={(e) => updateItem(index, 'description', e.target.value)}
                      className="w-full p-1 border rounded"
                    />
                  </td>
                  <td className="border border-gray-300 p-2">
                    <input
                      type="text"
                      value={item.hsn_sac}
                      onChange={(e) => updateItem(index, 'hsn_sac', e.target.value)}
                      className="w-full p-1 border rounded"
                    />
                  </td>
                  <td className="border border-gray-300 p-2">
                    <input
                      type="number"
                      step="0.01"
                      value={item.rate}
                      onChange={(e) => updateItem(index, 'rate', parseFloat(e.target.value) || 0)}
                      className="w-full p-1 border rounded"
                    />
                  </td>
                  <td className="border border-gray-300 p-2">
                    <input
                      type="number"
                      step="0.01"
                      value={item.qty}
                      onChange={(e) => updateItem(index, 'qty', parseFloat(e.target.value) || 0)}
                      className="w-full p-1 border rounded"
                    />
                  </td>
                  <td className="border border-gray-300 p-2">
                    <input
                      type="text"
                      value={item.unit}
                      onChange={(e) => updateItem(index, 'unit', e.target.value)}
                      className="w-full p-1 border rounded"
                    />
                  </td>
                  <td className="border border-gray-300 p-2">
                    ₹{(item.rate * item.qty).toFixed(2)}
                  </td>
                  <td className="border border-gray-300 p-2">
                    <button
                      onClick={() => removeItem(index)}
                      className="text-red-600 hover:text-red-800"
                    >
                      Remove
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <button onClick={addItem} className="mt-4 bg-gray-600 text-white px-4 py-2 rounded hover:bg-gray-700">
          Add Item
        </button>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div>
          <label className="block text-sm font-medium mb-1">Tax %</label>
          <input
            type="number"
            step="0.1"
            value={taxPct}
            onChange={(e) => setTaxPct(parseFloat(e.target.value) || 0)}
            className="w-full p-2 border rounded"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Discount %</label>
          <input
            type="number"
            step="0.1"
            value={discountPct}
            onChange={(e) => setDiscountPct(parseFloat(e.target.value) || 0)}
            className="w-full p-2 border rounded"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Grand Total</label>
          <div className="p-2 border rounded bg-gray-100">₹{grandTotal.toFixed(2)}</div>
        </div>
      </div>
      <button
        onClick={handleSubmit}
        disabled={loading}
        className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 disabled:opacity-50"
      >
        {loading ? 'Saving...' : '💾 Save & Generate PDF'}
      </button>
    </div>
  );
};

export default NewQuotation;
