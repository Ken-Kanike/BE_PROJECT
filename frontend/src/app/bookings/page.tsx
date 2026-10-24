'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';

export default function MyBookingsPage() {
  const [bookings, setBookings] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchBookings = async () => {
      try {
        const res = await fetch('http://127.0.0.1:8000/api/bookings');
        if (res.ok) {
          const data = await res.json();
          setBookings(data.bookings || []);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchBookings();
  }, []);

  return (
    <div style={{ maxWidth: '950px', margin: '28px auto', padding: '0 20px' }}>
      <div className="irctc-card" style={{ background: '#213d77', color: '#fff', textAlign: 'center', padding: '24px' }}>
        <h1 style={{ fontSize: '22px', fontWeight: 800, margin: 0 }}>
          🎫 मेरी बुकिंग व ई-टिकट इतिहास (My Bookings)
        </h1>
        <p style={{ fontSize: '13px', color: '#93c5fd', marginTop: '6px' }}>
          आपके द्वारा बुक किए गए सभी आरक्षित टिकट, कोच/बर्थ आवंटन व प्रिंट करने योग्य रसीदें
        </p>
      </div>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '40px', color: '#213d77', fontWeight: 700 }}>
          ⏳ बुकिंग रिकॉर्ड लोड हो रहे हैं...
        </div>
      ) : bookings.length === 0 ? (
        <div className="irctc-card" style={{ textAlign: 'center', padding: '40px' }}>
          <div style={{ fontSize: '32px', marginBottom: '8px' }}>🎟️</div>
          <div style={{ fontSize: '16px', fontWeight: 800, color: '#213d77' }}>
            अभी तक कोई टिकट बुक नहीं हुआ है।
          </div>
          <div style={{ fontSize: '13px', color: '#64748b', marginTop: '6px' }}>
            ट्रेन खोजें और इन-ऐप रेज़रपे डेमो पेमेंट से अपना पहला टिकट बुक करें।
          </div>
          <Link href="/trains" style={{ display: 'inline-block', marginTop: '16px', background: '#fb792b', color: '#fff', padding: '8px 18px', borderRadius: '6px', fontWeight: 700, fontSize: '13px' }}>
            ट्रेन खोजें ➔
          </Link>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          {bookings.map((b, idx) => (
            <div key={idx} className="irctc-card">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '1px solid #e2e8f0', paddingBottom: '12px', marginBottom: '12px' }}>
                <div>
                  <span style={{ fontSize: '11px', color: '#64748b', textTransform: 'uppercase', fontWeight: 700 }}>10-Digit PNR:</span>
                  <span style={{ fontSize: '18px', fontWeight: 900, color: '#213d77', marginLeft: '6px', letterSpacing: '1px' }}>
                    {b.pnr_number}
                  </span>
                </div>
                <div>
                  <span style={{ background: '#ecfdf5', color: '#047857', border: '1px solid #a7f3d0', padding: '4px 10px', borderRadius: '6px', fontSize: '11px', fontWeight: 800 }}>
                    {b.payment_status === 'PAID' ? '✅ BOOKING CONFIRMED (PAID)' : b.payment_status}
                  </span>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '10px', fontSize: '13px', marginBottom: '12px' }}>
                <div><strong>ट्रेन:</strong> #{b.train_number} - {b.train_name}</div>
                <div><strong>मार्ग:</strong> {b.source_station} ➔ {b.destination_station}</div>
                <div><strong>यात्रा तिथि:</strong> {b.journey_date}</div>
                <div><strong>श्रेणी / कोटा:</strong> {b.travel_class} ({b.quota || 'GN'})</div>
                <div><strong>कुल किराया:</strong> ₹{b.total_fare} (Paid via Razorpay)</div>
                <div><strong>यात्री संख्या:</strong> {(b.passengers || []).length} यात्री</div>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px', borderTop: '1px dashed #cbd5e1', paddingTop: '12px' }}>
                <Link
                  href={`/bookings/${b.pnr_number}`}
                  style={{ background: '#213d77', color: '#fff', padding: '8px 16px', borderRadius: '6px', fontSize: '13px', fontWeight: 700 }}
                >
                  📄 आधिकारिक ई-टिकट देखें व प्रिंट करें ➔
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
