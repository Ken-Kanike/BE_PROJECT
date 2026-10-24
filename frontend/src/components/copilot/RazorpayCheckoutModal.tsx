'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';

interface Passenger {
  name: string;
  age: number;
  gender: string;
  berth_preference: string;
}

interface RazorpayModalProps {
  isOpen: boolean;
  onClose: () => void;
  trainNumber?: string;
  trainName?: string;
  sourceStation?: string;
  destStation?: string;
  travelClass?: string;
  fareAmount?: number;
}

export const RazorpayCheckoutModal: React.FC<RazorpayModalProps> = ({
  isOpen,
  onClose,
  trainNumber = '12951',
  trainName = 'Tejas Rajdhani Express',
  sourceStation = 'MMCT',
  destStation = 'NDLS',
  travelClass = '3A',
  fareAmount = 1820
}) => {
  const router = useRouter();
  const [passengers, setPassengers] = useState<Passenger[]>([
    { name: '', age: 30, gender: 'M', berth_preference: 'LB' }
  ]);
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  if (!isOpen) return null;

  const totalFare = fareAmount * passengers.length;

  const handleAddPassenger = () => {
    if (passengers.length < 6) {
      setPassengers([...passengers, { name: '', age: 28, gender: 'M', berth_preference: 'MB' }]);
    }
  };

  const handlePassengerChange = (index: number, field: keyof Passenger, value: any) => {
    const updated = [...passengers];
    updated[index] = { ...updated[index], [field]: value };
    setPassengers(updated);
  };

  const handlePayNow = async () => {
    // Validate passengers
    for (let p of passengers) {
      if (!p.name.trim()) {
        setErrorMsg('कृपया सभी यात्रियों का नाम दर्ज करें (Please enter all passenger names).');
        return;
      }
    }
    setErrorMsg('');
    setIsProcessing(true);

    try {
      // 1. Create Razorpay Order on Backend
      const orderRes = await fetch('http://127.0.0.1:8000/api/payment/create-order', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          train_number: trainNumber,
          train_name: trainName,
          source: sourceStation,
          destination: destStation,
          journey_date: new Date(Date.now() + 86400000 * 2).toISOString().split('T')[0],
          travel_class: travelClass,
          quota: 'GN',
          passengers: passengers,
          contact_email: email || 'passenger.irctc@gmail.com',
          contact_phone: phone || '9876543210'
        })
      });

      if (!orderRes.ok) {
        throw new Error('Failed to create Razorpay payment order');
      }

      const orderData = await orderRes.json();

      // 2. Open Razorpay Checkout or Run Simulated Test Payment
      const razorpayKey = orderData.key_id || 'rzp_test_fllYL7w4K3aJOZ';

      if (typeof window !== 'undefined' && (window as any).Razorpay) {
        const options = {
          key: razorpayKey,
          amount: orderData.amount_paisa,
          currency: 'INR',
          name: 'Indian Railways / IRCTC',
          description: `Ticket #${trainNumber} (${travelClass}) - PNR ${orderData.pnr_number}`,
          order_id: orderData.order_id,
          handler: async function (response: any) {
            // 3. Verify Payment Signature on Backend
            await completeVerification(orderData.booking_id, response.razorpay_order_id, response.razorpay_payment_id, response.razorpay_signature);
          },
          prefill: {
            name: passengers[0].name,
            email: email || 'passenger@gmail.com',
            contact: phone || '9876543210'
          },
          theme: {
            color: '#213d77'
          }
        };

        const rzp = new (window as any).Razorpay(options);
        rzp.open();
        setIsProcessing(false);
      } else {
        // Fallback demo payment simulator
        await completeVerification(orderData.booking_id, orderData.order_id, 'pay_DEMO_' + Date.now(), 'demo_signature_ok');
      }
    } catch (err: any) {
      setIsProcessing(false);
      setErrorMsg(err.message || 'Payment initiation failed.');
    }
  };

  const completeVerification = async (bookingId: string, orderId: string, paymentId: string, signature: string) => {
    try {
      const verifyRes = await fetch('http://127.0.0.1:8000/api/payment/verify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          booking_id: bookingId,
          razorpay_order_id: orderId,
          razorpay_payment_id: paymentId,
          razorpay_signature: signature
        })
      });

      if (!verifyRes.ok) {
        throw new Error('Payment verification failed.');
      }

      const verifyData = await verifyRes.json();
      setIsProcessing(false);
      onClose();

      // Navigate to confirmed ERS ticket page
      router.push(`/bookings/${verifyData.pnr_number}`);
    } catch (err: any) {
      setIsProcessing(false);
      setErrorMsg(err.message || 'Payment verification failed.');
    }
  };

  return (
    <div className="modal-overlay">
      <div className="modal-content" style={{ maxWidth: '580px' }}>
        <div style={{ background: '#213d77', color: '#fff', padding: '16px 20px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div>
            <div style={{ fontSize: '16px', fontWeight: 800 }}>💳 IRCTC In-App Reservation & Checkout</div>
            <div style={{ fontSize: '11px', color: '#cbd5e1' }}>#{trainNumber} {trainName} | {sourceStation} ➔ {destStation} ({travelClass})</div>
          </div>
          <button onClick={onClose} style={{ background: 'transparent', border: 'none', color: '#fff', fontSize: '18px', cursor: 'pointer' }}>✕</button>
        </div>

        <div style={{ padding: '20px', maxHeight: '75vh', overflowY: 'auto' }}>
          <div style={{ fontSize: '13px', fontWeight: 800, color: '#213d77', marginBottom: '10px' }}>
            यात्री विवरण (Passenger Information)
          </div>

          {passengers.map((p, idx) => (
            <div key={idx} style={{ background: '#f8fafc', padding: '12px', borderRadius: '6px', border: '1px solid #e2e8f0', marginBottom: '10px' }}>
              <div style={{ fontSize: '11px', fontWeight: 700, color: '#64748b', marginBottom: '6px' }}>यात्री #{idx + 1}</div>
              <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr 1fr 1.5fr', gap: '8px' }}>
                <input
                  type="text"
                  placeholder="Full Name"
                  value={p.name}
                  onChange={(e) => handlePassengerChange(idx, 'name', e.target.value)}
                  style={{ border: '1px solid #cbd5e1', padding: '6px 8px', borderRadius: '4px', fontSize: '12px' }}
                />
                <input
                  type="number"
                  placeholder="Age"
                  value={p.age}
                  onChange={(e) => handlePassengerChange(idx, 'age', parseInt(e.target.value) || 30)}
                  style={{ border: '1px solid #cbd5e1', padding: '6px 8px', borderRadius: '4px', fontSize: '12px' }}
                />
                <select
                  value={p.gender}
                  onChange={(e) => handlePassengerChange(idx, 'gender', e.target.value)}
                  style={{ border: '1px solid #cbd5e1', padding: '6px 8px', borderRadius: '4px', fontSize: '12px' }}
                >
                  <option value="M">M</option>
                  <option value="F">F</option>
                  <option value="T">T</option>
                </select>
                <select
                  value={p.berth_preference}
                  onChange={(e) => handlePassengerChange(idx, 'berth_preference', e.target.value)}
                  style={{ border: '1px solid #cbd5e1', padding: '6px 8px', borderRadius: '4px', fontSize: '12px' }}
                >
                  <option value="LB">Lower</option>
                  <option value="MB">Middle</option>
                  <option value="UB">Upper</option>
                  <option value="SL">Side Lower</option>
                  <option value="SU">Side Upper</option>
                </select>
              </div>
            </div>
          ))}

          {passengers.length < 6 && (
            <button
              onClick={handleAddPassenger}
              style={{ background: '#f1f5f9', border: '1px dashed #cbd5e1', width: '100%', padding: '8px', borderRadius: '6px', fontSize: '12px', fontWeight: 700, color: '#213d77', cursor: 'pointer', marginBottom: '16px' }}
            >
              + और यात्री जोड़ें (Add Another Passenger)
            </button>
          )}

          {/* Contact Details for E-Ticket */}
          <div style={{ fontSize: '13px', fontWeight: 800, color: '#213d77', margin: '14px 0 8px' }}>
            ई-टिकट डिलीवरी संपर्क (Contact Details)
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', marginBottom: '14px' }}>
            <input
              type="email"
              placeholder="Email (for E-Ticket PDF)"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              style={{ border: '1px solid #cbd5e1', padding: '8px 10px', borderRadius: '4px', fontSize: '12px' }}
            />
            <input
              type="tel"
              placeholder="Mobile Number (for SMS)"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              style={{ border: '1px solid #cbd5e1', padding: '8px 10px', borderRadius: '4px', fontSize: '12px' }}
            />
          </div>

          {/* Fare Summary Box */}
          <div style={{ background: '#eff6ff', border: '1px solid #bfdbfe', borderRadius: '6px', padding: '12px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
            <div>
              <div style={{ fontSize: '12px', color: '#1e40af', fontWeight: 700 }}>कुल किराया (Total Amount):</div>
              <div style={{ fontSize: '10px', color: '#64748b' }}>₹{fareAmount} × {passengers.length} Yatri (incl. GST)</div>
            </div>
            <div style={{ fontSize: '20px', fontWeight: 900, color: '#213d77' }}>
              ₹{totalFare.toFixed(2)}
            </div>
          </div>

          {errorMsg && (
            <div style={{ color: '#dc2626', fontSize: '12px', fontWeight: 600, marginBottom: '12px' }}>
              ⚠️ {errorMsg}
            </div>
          )}

          <button
            onClick={handlePayNow}
            disabled={isProcessing}
            style={{ width: '100%', background: '#fb792b', color: '#ffffff', border: 'none', padding: '12px', borderRadius: '6px', fontSize: '15px', fontWeight: 800, cursor: isProcessing ? 'not-allowed' : 'pointer' }}
          >
            {isProcessing ? '⏳ Processing Payment...' : `💳 Pay ₹${totalFare.toFixed(2)} via Razorpay`}
          </button>
        </div>
      </div>
    </div>
  );
};
