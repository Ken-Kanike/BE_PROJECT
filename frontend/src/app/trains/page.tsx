'use client';

import React, { useState, useEffect, Suspense } from 'react';
import { useSearchParams } from 'next/navigation';
import { 
  Calendar, 
  Radio, 
  Loader2, 
  AlertTriangle, 
  Clock, 
  CreditCard, 
  ArrowRight, 
  Train 
} from 'lucide-react';
import { RazorpayCheckoutModal } from '@/components/copilot/RazorpayCheckoutModal';
import { useLanguage } from '@/context/LanguageContext';

function TrainSearchContent() {
  const searchParams = useSearchParams();
  const { language, t } = useLanguage();
  const isHi = language === 'hi';

  const source = searchParams.get('from') || 'MMCT';
  const destination = searchParams.get('to') || 'NDLS';
  const date = searchParams.get('date') || '2026-10-26';

  const [trains, setTrains] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  // Modal checkout state
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [selectedTrain, setSelectedTrain] = useState<any>(null);
  const [selectedClass, setSelectedClass] = useState('3A');
  const [selectedFare, setSelectedFare] = useState(1820);

  useEffect(() => {
    const fetchTrains = async () => {
      setIsLoading(true);
      try {
        const res = await fetch(`http://127.0.0.1:8000/api/search/trains?source=${source}&destination=${destination}`);
        if (res.ok) {
          const data = await res.json();
          setTrains(data.trains || []);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchTrains();
  }, [source, destination]);

  const handleBookClick = (train: any, cls: string, fare: number) => {
    setSelectedTrain(train);
    setSelectedClass(cls);
    setSelectedFare(fare);
    setIsModalOpen(true);
  };

  return (
    <div style={{ maxWidth: '1100px', margin: '24px auto', padding: '0 20px' }}>
      {/* Route Header Strip */}
      <div className="irctc-card" style={{ background: '#213d77', color: '#ffffff', marginBottom: '20px', borderRadius: '10px' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '14px', padding: '16px 20px' }}>
          <div>
            <div style={{ fontSize: '11px', color: '#93c5fd', textTransform: 'uppercase', fontWeight: 800, letterSpacing: '0.5px' }}>
              {isHi ? 'ट्रेन खोज परिणाम' : 'Train Search Results'}
            </div>
            <div style={{ fontSize: '22px', fontWeight: 900, display: 'flex', alignItems: 'center', gap: '8px', marginTop: '4px' }}>
              <span>{source}</span>
              <ArrowRight size={18} />
              <span>{destination}</span>
            </div>
          </div>
          <div style={{ textAlign: 'right', fontSize: '13px', display: 'flex', flexDirection: 'column', gap: '4px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', justifyContent: 'flex-end' }}>
              <Calendar size={13} />
              <span>{isHi ? 'यात्रा तिथि:' : 'Journey Date:'} <strong>{date}</strong></span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#86efac', fontWeight: 700, fontSize: '12px' }}>
              <Radio size={12} className="animate-pulse" />
              <span>{t('telemetryActive')}</span>
            </div>
          </div>
        </div>
      </div>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '60px 20px', color: '#213d77', fontWeight: 700, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '12px' }}>
          <Loader2 size={32} className="animate-spin text-blue-700" />
          <span>{isHi ? 'लाइव सीटें व ट्रेन अनुसूची लोड हो रही है...' : 'Fetching live seats and train schedule...'}</span>
        </div>
      ) : trains.length === 0 ? (
        <div className="irctc-card" style={{ textAlign: 'center', padding: '40px', background: '#ffffff', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
          <AlertTriangle size={32} style={{ color: '#f59e0b', margin: '0 auto 10px' }} />
          <div style={{ fontWeight: 700, color: '#1e293b' }}>
            {isHi ? 'दिए गए मार्ग के लिए कोई सीधी ट्रेन उपलब्ध नहीं है। कृपया स्टेशन बदलें।' : 'No direct trains available for this route. Please check alternative stations.'}
          </div>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {trains.map((train, idx) => (
            <div key={idx} className="irctc-card" style={{ background: '#ffffff', borderRadius: '10px', padding: '20px', border: '1px solid #cbd5e1', boxShadow: '0 2px 8px rgba(0,0,0,0.04)' }}>
              {/* Train Header */}
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '10px', borderBottom: '1px solid #f1f5f9', paddingBottom: '12px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                  <span style={{ background: '#e0f2fe', color: '#0369a1', fontWeight: 900, padding: '3px 8px', borderRadius: '4px', fontSize: '13px' }}>
                    #{train.train_number}
                  </span>
                  <span style={{ fontSize: '17px', fontWeight: 800, color: '#213d77' }}>
                    {train.train_name}
                  </span>
                </div>
                <div style={{ fontSize: '12px', color: '#64748b' }}>
                  {isHi ? 'संचालन:' : 'Runs On:'} <strong style={{ color: '#16a34a' }}>M T W T F S S (Daily)</strong>
                </div>
              </div>

              {/* Schedule Info */}
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '16px 0', borderBottom: '1px dashed #cbd5e1', flexWrap: 'wrap', gap: '14px' }}>
                <div>
                  <div style={{ fontSize: '20px', fontWeight: 900, color: '#213d77' }}>{train.departure_time}</div>
                  <div style={{ fontSize: '12px', color: '#64748b', fontWeight: 600 }}>{train.from_station}</div>
                </div>

                <div style={{ textAlign: 'center', color: '#64748b', fontSize: '11px', fontWeight: 700 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '4px', justifyContent: 'center' }}>
                    <Clock size={12} />
                    <span>{train.duration}</span>
                  </div>
                  <div style={{ borderTop: '2px dashed #93c5fd', width: '80px', margin: '4px auto' }}></div>
                  <div>Direct Non-Stop</div>
                </div>

                <div style={{ textAlign: 'right' }}>
                  <div style={{ fontSize: '20px', fontWeight: 900, color: '#213d77' }}>{train.arrival_time}</div>
                  <div style={{ fontSize: '12px', color: '#64748b', fontWeight: 600 }}>{train.to_station}</div>
                </div>
              </div>

              {/* Live Seat Availability & Fare Matrix */}
              <div style={{ marginTop: '16px' }}>
                <div style={{ fontSize: '12px', fontWeight: 800, color: '#213d77', marginBottom: '10px' }}>
                  {isHi ? 'लाइव सीट उपलब्धता व किराया:' : 'Live Seat Availability & Fare:'}
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: '10px' }}>
                  <div
                    onClick={() => handleBookClick(train, '3A', 1820)}
                    style={{ background: '#f8fafc', border: '1px solid #cbd5e1', borderRadius: '8px', padding: '10px', textAlign: 'center', cursor: 'pointer', transition: 'border-color 0.15s' }}
                  >
                    <div style={{ fontSize: '11px', fontWeight: 800, color: '#475569' }}>3A (AC 3 Tier)</div>
                    <div style={{ background: '#ecfdf5', color: '#047857', fontWeight: 900, fontSize: '12px', padding: '2px 6px', borderRadius: '4px', margin: '4px 0' }}>AVL 38</div>
                    <div style={{ fontSize: '12px', fontWeight: 800, color: '#213d77' }}>₹1,820</div>
                  </div>

                  <div
                    onClick={() => handleBookClick(train, '2A', 2580)}
                    style={{ background: '#f8fafc', border: '1px solid #cbd5e1', borderRadius: '8px', padding: '10px', textAlign: 'center', cursor: 'pointer' }}
                  >
                    <div style={{ fontSize: '11px', fontWeight: 800, color: '#475569' }}>2A (AC 2 Tier)</div>
                    <div style={{ background: '#fffbeb', color: '#b45309', fontWeight: 900, fontSize: '12px', padding: '2px 6px', borderRadius: '4px', margin: '4px 0' }}>RAC 6</div>
                    <div style={{ fontSize: '12px', fontWeight: 800, color: '#213d77' }}>₹2,580</div>
                  </div>

                  <div
                    onClick={() => handleBookClick(train, '1A', 4350)}
                    style={{ background: '#f8fafc', border: '1px solid #cbd5e1', borderRadius: '8px', padding: '10px', textAlign: 'center', cursor: 'pointer' }}
                  >
                    <div style={{ fontSize: '11px', fontWeight: 800, color: '#475569' }}>1A (First AC)</div>
                    <div style={{ background: '#fef2f2', color: '#b91c1c', fontWeight: 900, fontSize: '12px', padding: '2px 6px', borderRadius: '4px', margin: '4px 0' }}>WL 2</div>
                    <div style={{ fontSize: '12px', fontWeight: 800, color: '#213d77' }}>₹4,350</div>
                  </div>

                  <div
                    onClick={() => handleBookClick(train, 'SL', 640)}
                    style={{ background: '#f8fafc', border: '1px solid #cbd5e1', borderRadius: '8px', padding: '10px', textAlign: 'center', cursor: 'pointer' }}
                  >
                    <div style={{ fontSize: '11px', fontWeight: 800, color: '#475569' }}>SL (Sleeper)</div>
                    <div style={{ background: '#ecfdf5', color: '#047857', fontWeight: 900, fontSize: '12px', padding: '2px 6px', borderRadius: '4px', margin: '4px 0' }}>AVL 112</div>
                    <div style={{ fontSize: '12px', fontWeight: 800, color: '#213d77' }}>₹640</div>
                  </div>
                </div>
              </div>

              {/* Action Button Row */}
              <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '16px' }}>
                <button
                  onClick={() => handleBookClick(train, '3A', 1820)}
                  style={{
                    background: '#fb792b',
                    color: '#ffffff',
                    border: 'none',
                    padding: '9px 18px',
                    borderRadius: '6px',
                    fontSize: '13px',
                    fontWeight: 800,
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '6px'
                  }}
                >
                  <CreditCard size={15} />
                  <span>{isHi ? 'इन-ऐप टिकट बुक करें' : 'Book Ticket In-App'}</span>
                  <ArrowRight size={14} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Razorpay In-App Checkout Modal */}
      {selectedTrain && (
        <RazorpayCheckoutModal
          isOpen={isModalOpen}
          onClose={() => setIsModalOpen(false)}
          trainNumber={selectedTrain.train_number}
          trainName={selectedTrain.train_name}
          sourceStation={selectedTrain.from_station}
          destStation={selectedTrain.to_station}
          travelClass={selectedClass}
          fareAmount={selectedFare}
        />
      )}
    </div>
  );
}

export default function TrainSearchPage() {
  return (
    <Suspense fallback={<div style={{ textAlign: 'center', padding: '60px' }}>Loading search...</div>}>
      <TrainSearchContent />
    </Suspense>
  );
}
