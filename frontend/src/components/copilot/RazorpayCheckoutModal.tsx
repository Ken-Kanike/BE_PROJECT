'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { CreditCard, Users, Mail, Phone, ShieldCheck, Plus, X, Loader2, AlertTriangle, ArrowRight, Trash2 } from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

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
  const { language } = useLanguage();
  const isHi = language === 'hi';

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

  const handleRemovePassenger = (index: number) => {
    if (passengers.length > 1) {
      setPassengers(passengers.filter((_, idx) => idx !== index));
    }
  };

  const handlePassengerChange = (index: number, field: keyof Passenger, value: any) => {
    const updated = [...passengers];
    updated[index] = { ...updated[index], [field]: value };
    setPassengers(updated);
  };

  const handlePayNow = async () => {
    for (let i = 0; i < passengers.length; i++) {
      if (!passengers[i].name.trim()) {
        setErrorMsg(isHi ? `कृपया यात्री #${i + 1} का पूरा नाम दर्ज करें।` : `Please enter name for passenger #${i + 1}.`);
        return;
      }
    }

    setIsProcessing(true);
    setErrorMsg('');

    try {
      let orderRes = await fetch('http://127.0.0.1:8000/api/payment/create-order', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          train_number: trainNumber,
          train_name: trainName,
          source: sourceStation,
          destination: destStation,
          journey_date: '2026-10-26',
          travel_class: travelClass,
          quota: 'GN',
          passengers: passengers,
          contact_email: email || 'passenger@gmail.com',
          contact_phone: phone || '9876543210'
        })
      });

      if (!orderRes.ok) {
        orderRes = await fetch('/api/payment/create-order', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            train_number: trainNumber,
            train_name: trainName,
            source: sourceStation,
            destination: destStation,
            journey_date: '2026-10-26',
            travel_class: travelClass,
            quota: 'GN',
            passengers: passengers,
            contact_email: email || 'passenger@gmail.com',
            contact_phone: phone || '9876543210'
          })
        });
      }

      if (!orderRes.ok) {
        throw new Error('Order creation failed on backend server.');
      }

      const orderData = await orderRes.json();
      const razorpayKey = orderData.key_id || 'rzp_test_fllYL7w4K3aJOZ';

      const executeVerification = async (payId: string, sig: string) => {
        let verifyRes = await fetch('http://127.0.0.1:8000/api/payment/verify', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            booking_id: orderData.booking_id,
            razorpay_order_id: orderData.order_id,
            razorpay_payment_id: payId,
            razorpay_signature: sig
          })
        });

        if (!verifyRes.ok) {
          verifyRes = await fetch('/api/payment/verify', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              booking_id: orderData.booking_id,
              razorpay_order_id: orderData.order_id,
              razorpay_payment_id: payId,
              razorpay_signature: sig
            })
          });
        }

        if (!verifyRes.ok) {
          throw new Error('Payment signature verification failed.');
        }

        const verifyData = await verifyRes.json();
        setIsProcessing(false);
        onClose();
        router.push(`/bookings/${verifyData.pnr_number}`);
      };

      if (typeof window !== 'undefined' && (window as any).Razorpay) {
        const options = {
          key: razorpayKey,
          amount: orderData.amount_paisa,
          currency: 'INR',
          name: 'Indian Railways / IRCTC',
          description: `Train #${trainNumber} (${travelClass}) - PNR ${orderData.pnr_number}`,
          order_id: orderData.order_id,
          handler: async function (response: any) {
            await executeVerification(response.razorpay_payment_id, response.razorpay_signature);
          },
          prefill: {
            name: passengers[0].name,
            email: email || 'passenger@gmail.com',
            contact: phone || '9876543210'
          },
          theme: { color: '#213d77' }
        };
        const rzp = new (window as any).Razorpay(options);
        rzp.open();
        setIsProcessing(false);
      } else {
        await executeVerification('pay_TEST_' + Date.now(), 'simulated_test_sig');
      }
    } catch (err: any) {
      setIsProcessing(false);
      setErrorMsg(err.message || 'Payment processing failed.');
    }
  };

  return (
    <div
      className="modal-overlay"
      role="dialog"
      aria-modal="true"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        width: '100vw',
        height: '100vh',
        background: 'rgba(8, 43, 94, 0.75)',
        backdropFilter: 'blur(6px)',
        WebkitBackdropFilter: 'blur(6px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 99999,
        padding: '16px',
        boxSizing: 'border-box'
      }}
    >
      <div
        className="modal-content"
        onClick={(e) => e.stopPropagation()}
        style={{
          background: '#ffffff',
          borderRadius: '12px',
          boxShadow: '0 25px 60px -15px rgba(0, 0, 0, 0.5)',
          width: '100%',
          maxWidth: '560px',
          overflow: 'hidden',
          position: 'relative',
          margin: 'auto'
        }}
      >
        <div style={{ background: '#213d77', color: '#fff', padding: '16px 20px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div>
            <div style={{ fontSize: '15px', fontWeight: 800, display: 'flex', alignItems: 'center', gap: '8px' }}>
              <CreditCard size={18} />
              <span>{isHi ? 'आईआरसीटीसी इन-ऐप टिकट आरक्षण व भुगतान' : 'IRCTC In-App Reservation & Checkout'}</span>
            </div>
            <div style={{ fontSize: '11px', color: '#cbd5e1', marginTop: '2px', display: 'flex', alignItems: 'center', gap: '4px' }}>
              <span>#{trainNumber} {trainName} | {sourceStation}</span>
              <ArrowRight size={11} />
              <span>{destStation} ({travelClass})</span>
            </div>
          </div>
          <button 
            onClick={onClose} 
            style={{ background: 'transparent', border: 'none', color: '#fff', cursor: 'pointer', display: 'flex', alignItems: 'center', padding: '4px' }}
            aria-label="Close checkout modal"
          >
            <X size={18} />
          </button>
        </div>

        <div style={{ padding: '20px', maxHeight: 'calc(85vh - 75px)', overflowY: 'auto', boxSizing: 'border-box' }}>
          <div style={{ fontSize: '13px', fontWeight: 800, color: '#213d77', marginBottom: '10px', display: 'flex', alignItems: 'center', gap: '6px' }}>
            <Users size={15} />
            <span>{isHi ? 'यात्री विवरण' : 'Passenger Information'}</span>
          </div>

          {passengers.map((p, idx) => (
            <div
              key={idx}
              style={{
                background: '#f8fafc',
                padding: '12px',
                borderRadius: '8px',
                border: '1px solid #e2e8f0',
                marginBottom: '12px',
                boxSizing: 'border-box'
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                <span style={{ fontSize: '11px', fontWeight: 800, color: '#213d77' }}>
                  {isHi ? `यात्री #${idx + 1}` : `Passenger #${idx + 1}`}
                </span>
                {passengers.length > 1 && (
                  <button
                    type="button"
                    onClick={() => handleRemovePassenger(idx)}
                    style={{
                      background: 'transparent',
                      border: 'none',
                      color: '#ef4444',
                      fontSize: '11px',
                      fontWeight: 700,
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '3px',
                      padding: '2px 4px'
                    }}
                  >
                    <Trash2 size={12} />
                    <span>{isHi ? 'हटाएं' : 'Remove'}</span>
                  </button>
                )}
              </div>

              {/* Passenger Full Name */}
              <div style={{ marginBottom: '8px' }}>
                <input
                  type="text"
                  placeholder={isHi ? 'पूरा नाम (आईडी के अनुसार)' : 'Full Name (as per ID proof)'}
                  value={p.name}
                  onChange={(e) => handlePassengerChange(idx, 'name', e.target.value)}
                  style={{
                    width: '100%',
                    boxSizing: 'border-box',
                    border: '1.5px solid #cbd5e1',
                    padding: '8px 12px',
                    borderRadius: '6px',
                    fontSize: '13px',
                    color: '#1e293b'
                  }}
                />
              </div>

              {/* Age, Gender & Berth 3-column row */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.2fr 1.6fr', gap: '8px', boxSizing: 'border-box' }}>
                <div>
                  <input
                    type="number"
                    min="1"
                    max="120"
                    placeholder={isHi ? 'उम्र' : 'Age'}
                    value={p.age}
                    onChange={(e) => handlePassengerChange(idx, 'age', parseInt(e.target.value) || 30)}
                    style={{
                      width: '100%',
                      boxSizing: 'border-box',
                      border: '1.5px solid #cbd5e1',
                      padding: '8px 10px',
                      borderRadius: '6px',
                      fontSize: '13px',
                      color: '#1e293b'
                    }}
                  />
                </div>
                <div>
                  <select
                    value={p.gender}
                    onChange={(e) => handlePassengerChange(idx, 'gender', e.target.value)}
                    style={{
                      width: '100%',
                      boxSizing: 'border-box',
                      border: '1.5px solid #cbd5e1',
                      padding: '8px 8px',
                      borderRadius: '6px',
                      fontSize: '13px',
                      background: '#fff',
                      color: '#1e293b'
                    }}
                  >
                    <option value="M">{isHi ? 'पुरुष' : 'Male'}</option>
                    <option value="F">{isHi ? 'महिला' : 'Female'}</option>
                    <option value="T">{isHi ? 'अन्य' : 'Other'}</option>
                  </select>
                </div>
                <div>
                  <select
                    value={p.berth_preference}
                    onChange={(e) => handlePassengerChange(idx, 'berth_preference', e.target.value)}
                    style={{
                      width: '100%',
                      boxSizing: 'border-box',
                      border: '1.5px solid #cbd5e1',
                      padding: '8px 8px',
                      borderRadius: '6px',
                      fontSize: '13px',
                      background: '#fff',
                      color: '#1e293b'
                    }}
                  >
                    <option value="LB">Lower (LB)</option>
                    <option value="MB">Middle (MB)</option>
                    <option value="UB">Upper (UB)</option>
                    <option value="SL">Side Lower (SL)</option>
                    <option value="SU">Side Upper (SU)</option>
                  </select>
                </div>
              </div>
            </div>
          ))}

          {passengers.length < 6 && (
            <button
              onClick={handleAddPassenger}
              style={{
                background: '#f1f5f9',
                border: '1.5px dashed #cbd5e1',
                width: '100%',
                padding: '9px',
                borderRadius: '6px',
                fontSize: '12px',
                fontWeight: 700,
                color: '#213d77',
                cursor: 'pointer',
                marginBottom: '16px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '6px',
                boxSizing: 'border-box'
              }}
            >
              <Plus size={14} />
              <span>{isHi ? 'अन्य यात्री जोड़ें' : 'Add Another Passenger'}</span>
            </button>
          )}

          {/* Contact Details for E-Ticket */}
          <div style={{ fontSize: '13px', fontWeight: 800, color: '#213d77', margin: '14px 0 8px', display: 'flex', alignItems: 'center', gap: '6px' }}>
            <Mail size={14} />
            <span>{isHi ? 'ई-टिकट डिलीवरी संपर्क' : 'Contact Details for E-Ticket'}</span>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', marginBottom: '14px', boxSizing: 'border-box' }}>
            <input
              type="email"
              placeholder={isHi ? 'ईमेल पता' : 'Email (for E-Ticket PDF)'}
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              style={{
                width: '100%',
                boxSizing: 'border-box',
                border: '1.5px solid #cbd5e1',
                padding: '8px 10px',
                borderRadius: '6px',
                fontSize: '12px'
              }}
            />
            <input
              type="tel"
              placeholder={isHi ? 'मोबाइल नंबर' : 'Mobile Number (for SMS)'}
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              style={{
                width: '100%',
                boxSizing: 'border-box',
                border: '1.5px solid #cbd5e1',
                padding: '8px 10px',
                borderRadius: '6px',
                fontSize: '12px'
              }}
            />
          </div>

          {/* Fare Summary Box */}
          <div style={{ background: '#eff6ff', border: '1px solid #bfdbfe', borderRadius: '8px', padding: '12px 16px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', boxSizing: 'border-box' }}>
            <div>
              <div style={{ fontSize: '12px', color: '#1e40af', fontWeight: 700 }}>
                {isHi ? 'कुल किराया:' : 'Total Amount:'}
              </div>
              <div style={{ fontSize: '11px', color: '#64748b' }}>
                ₹{fareAmount} × {passengers.length} {isHi ? 'यात्री (जीएसटी सहित)' : 'Passenger(s) (incl. GST)'}
              </div>
            </div>
            <div style={{ fontSize: '20px', fontWeight: 900, color: '#213d77' }}>
              ₹{totalFare.toFixed(2)}
            </div>
          </div>

          {errorMsg && (
            <div style={{ color: '#dc2626', background: '#fef2f2', border: '1px solid #fecaca', padding: '8px 12px', borderRadius: '6px', fontSize: '12px', fontWeight: 600, marginBottom: '14px', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <AlertTriangle size={14} />
              <span>{errorMsg}</span>
            </div>
          )}

          <button
            onClick={handlePayNow}
            disabled={isProcessing}
            style={{
              width: '100%',
              background: '#fb792b',
              color: '#ffffff',
              border: 'none',
              padding: '13px',
              borderRadius: '6px',
              fontSize: '14px',
              fontWeight: 800,
              cursor: isProcessing ? 'not-allowed' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '8px',
              boxSizing: 'border-box',
              transition: 'background 0.2s'
            }}
          >
            {isProcessing ? (
              <>
                <Loader2 size={16} className="animate-spin" />
                <span>{isHi ? 'भुगतान सत्यापित हो रहा है...' : 'Processing Payment...'}</span>
              </>
            ) : (
              <>
                <ShieldCheck size={16} />
                <span>{isHi ? `₹${totalFare.toFixed(2)} का भुगतान करें (Razorpay)` : `Pay ₹${totalFare.toFixed(2)} via Razorpay`}</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};
