'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { Ticket, RefreshCw, Loader2, CheckCircle2, User, FileText, ArrowRight } from 'lucide-react';
import { useLanguage } from '@/context/LanguageContext';

export default function MyBookingsPage() {
  const { language } = useLanguage();
  const isHi = language === 'hi';

  const [bookings, setBookings] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  const fetchBookings = async () => {
    setIsLoading(true);
    try {
      let res = await fetch('/api/bookings', { cache: 'no-store' });
      if (!res.ok) {
        res = await fetch('http://127.0.0.1:8000/api/bookings', { cache: 'no-store' });
      }
      if (res.ok) {
        const data = await res.json();
        setBookings(data.bookings || []);
      }
    } catch {
      try {
        const directRes = await fetch('http://127.0.0.1:8000/api/bookings', { cache: 'no-store' });
        if (directRes.ok) {
          const directData = await directRes.json();
          setBookings(directData.bookings || []);
        }
      } catch {}
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchBookings();
  }, []);

  return (
    <div style={{ maxWidth: '950px', margin: '28px auto', padding: '0 20px' }}>
      <div className="irctc-card" style={{ background: '#213d77', color: '#fff', textAlign: 'center', padding: '24px', position: 'relative', borderRadius: '10px' }}>
        <h1 style={{ fontSize: '22px', fontWeight: 800, margin: 0 }}>
          {isHi ? 'मेरी बुकिंग व ई-टिकट इतिहास' : 'My Bookings & E-Ticket History'}
        </h1>
        <p style={{ fontSize: '13px', color: '#93c5fd', marginTop: '6px' }}>
          {isHi ? 'आरक्षित टिकट, कोच/बर्थ आवंटन व प्रिंट करने योग्य आधिकारिक रसीदें' : 'All reserved train tickets, coach/berth allocations, and printable reservation slips'}
        </p>
        <button
          onClick={fetchBookings}
          style={{
            position: 'absolute',
            right: '20px',
            top: '24px',
            background: 'rgba(255,255,255,0.15)',
            color: '#fff',
            border: '1px solid rgba(255,255,255,0.3)',
            padding: '6px 12px',
            borderRadius: '6px',
            fontSize: '12px',
            cursor: 'pointer',
            fontWeight: 700,
            display: 'flex',
            alignItems: 'center',
            gap: '6px'
          }}
        >
          <RefreshCw size={13} />
          <span>{isHi ? 'रीफ्रेश करें' : 'Refresh'}</span>
        </button>
      </div>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '40px', color: '#213d77', fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px' }}>
          <Loader2 size={24} className="animate-spin text-blue-700" />
          <span>{isHi ? 'बुकिंग रिकॉर्ड लोड हो रहे हैं...' : 'Loading booking records...'}</span>
        </div>
      ) : bookings.length === 0 ? (
        <div className="irctc-card" style={{ textAlign: 'center', padding: '40px', background: '#ffffff', borderRadius: '10px', border: '1px solid #cbd5e1', marginTop: '20px' }}>
          <Ticket size={36} style={{ color: '#64748b', margin: '0 auto 10px' }} />
          <div style={{ fontSize: '16px', fontWeight: 800, color: '#213d77' }}>
            {isHi ? 'अभी तक कोई टिकट बुक नहीं हुआ है।' : 'No tickets booked yet.'}
          </div>
          <div style={{ fontSize: '13px', color: '#64748b', marginTop: '6px' }}>
            {isHi ? 'ट्रेन खोजें और इन-ऐप रेज़रपे टेस्ट पेमेंट से अपना पहला टिकट बुक करें।' : 'Search trains and book your ticket using in-app Razorpay checkout.'}
          </div>
          <Link href="/trains" style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', marginTop: '16px', background: '#fb792b', color: '#fff', padding: '9px 18px', borderRadius: '6px', fontWeight: 700, fontSize: '13px' }}>
            <span>{isHi ? 'ट्रेन खोजें' : 'Find Trains'}</span>
            <ArrowRight size={14} />
          </Link>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '14px', marginTop: '20px' }}>
          {bookings.map((b, idx) => (
            <div key={idx} className="irctc-card" style={{ background: '#ffffff', borderRadius: '10px', padding: '20px', border: '1px solid #cbd5e1', boxShadow: '0 2px 8px rgba(0,0,0,0.04)' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '1px solid #e2e8f0', paddingBottom: '12px', marginBottom: '12px' }}>
                <div>
                  <span style={{ fontSize: '11px', color: '#64748b', textTransform: 'uppercase', fontWeight: 700 }}>10-Digit PNR:</span>
                  <span style={{ fontSize: '18px', fontWeight: 900, color: '#213d77', marginLeft: '6px', letterSpacing: '1px' }}>
                    {b.pnr_number}
                  </span>
                </div>
                <div>
                  <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px', background: '#ecfdf5', color: '#047857', border: '1px solid #a7f3d0', padding: '4px 10px', borderRadius: '6px', fontSize: '11px', fontWeight: 800 }}>
                    <CheckCircle2 size={12} />
                    <span>{b.payment_status === 'PAID' ? 'CONFIRMED (PAID)' : b.payment_status}</span>
                  </span>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '10px', fontSize: '13px', marginBottom: '12px' }}>
                <div><strong>{isHi ? 'ट्रेन:' : 'Train:'}</strong> #{b.train_number} - {b.train_name}</div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <strong>{isHi ? 'मार्ग:' : 'Route:'}</strong>
                  <span>{b.source_station}</span>
                  <ArrowRight size={11} />
                  <span>{b.destination_station}</span>
                </div>
                <div><strong>{isHi ? 'यात्रा तिथि:' : 'Journey Date:'}</strong> {b.journey_date}</div>
                <div><strong>{isHi ? 'श्रेणी / कोटा:' : 'Class / Quota:'}</strong> {b.travel_class} ({b.quota || 'GN'})</div>
                <div><strong>{isHi ? 'कुल किराया:' : 'Total Fare:'}</strong> ₹{b.total_fare} (Razorpay)</div>
                <div><strong>{isHi ? 'बुकिंग आईडी:' : 'Booking ID:'}</strong> {b.booking_id}</div>
              </div>

              {b.passengers && b.passengers.length > 0 && (
                <div style={{ background: '#f8fafc', padding: '10px 14px', borderRadius: '6px', marginBottom: '12px', border: '1px solid #e2e8f0' }}>
                  <div style={{ fontSize: '11px', fontWeight: 700, color: '#475569', marginBottom: '6px' }}>
                    {isHi ? 'यात्री सूची:' : 'Passenger Manifest:'}
                  </div>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                    {b.passengers.map((p: any, pIdx: number) => (
                      <span key={pIdx} style={{ display: 'inline-flex', alignItems: 'center', gap: '4px', background: '#e0e7ff', color: '#1e3a8a', padding: '3px 8px', borderRadius: '4px', fontSize: '12px', fontWeight: 600 }}>
                        <User size={12} />
                        <span>{p.name || `Passenger ${pIdx + 1}`} ({p.age || '—'} / {p.gender || 'M'}) {p.berth_preference ? `[${p.berth_preference}]` : ''}</span>
                      </span>
                    ))}
                  </div>
                </div>
              )}

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px', borderTop: '1px dashed #cbd5e1', paddingTop: '12px' }}>
                <Link
                  href={`/bookings/${b.pnr_number}`}
                  style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', background: '#213d77', color: '#fff', padding: '8px 16px', borderRadius: '6px', fontSize: '13px', fontWeight: 700 }}
                >
                  <FileText size={14} />
                  <span>{isHi ? 'आधिकारिक ई-टिकट देखें व प्रिंट करें' : 'View & Print Official E-Ticket (ERS)'}</span>
                  <ArrowRight size={14} />
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
