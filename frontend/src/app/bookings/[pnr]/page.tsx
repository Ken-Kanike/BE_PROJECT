'use client';

import React, { useState, useEffect } from 'react';
import { useParams } from 'next/navigation';
import Link from 'next/link';

export default function TicketPrintPage() {
  const params = useParams();
  const pnr = (params.pnr as string) || '';
  const [ticketHtml, setTicketHtml] = useState<string>('');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    if (!pnr) return;
    const fetchTicket = async () => {
      try {
        const res = await fetch(`http://127.0.0.1:8000/api/bookings/${pnr}/ticket`);
        if (res.ok) {
          const html = await res.text();
          setTicketHtml(html);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchTicket();
  }, [pnr]);

  return (
    <div style={{ maxWidth: '900px', margin: '20px auto', padding: '0 16px' }}>
      {/* Top Action Bar */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
        <Link
          href="/bookings"
          style={{ background: '#f1f5f9', color: '#213d77', padding: '8px 14px', borderRadius: '6px', fontSize: '13px', fontWeight: 700, border: '1px solid #cbd5e1' }}
        >
          ← वापस जाएं (Back to My Bookings)
        </Link>

        <button
          onClick={() => window.print()}
          style={{ background: '#fb792b', color: '#fff', border: 'none', padding: '10px 20px', borderRadius: '6px', fontSize: '14px', fontWeight: 800, cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px' }}
        >
          <span>🖨️</span>
          <span>टिकट प्रिंट / PDF डाउनलोड करें</span>
        </button>
      </div>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '60px', color: '#213d77', fontWeight: 700 }}>
          ⏳ आधिकारिक ई-टिकट लोड हो रहा है...
        </div>
      ) : (
        <div
          style={{ width: '100%', minHeight: '600px' }}
          dangerouslySetInnerHTML={{ __html: ticketHtml }}
        />
      )}
    </div>
  );
}
