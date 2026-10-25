'use client';

import React, { useState, useEffect } from 'react';
import { useParams } from 'next/navigation';
import Link from 'next/link';
import { ArrowLeft, Printer, Loader2 } from 'lucide-react';
import { useLanguage } from '@/context/LanguageContext';

export default function TicketPrintPage() {
  const params = useParams();
  const { language } = useLanguage();
  const isHi = language === 'hi';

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
          style={{ background: '#f1f5f9', color: '#213d77', padding: '8px 14px', borderRadius: '6px', fontSize: '13px', fontWeight: 700, border: '1px solid #cbd5e1', display: 'flex', alignItems: 'center', gap: '6px' }}
        >
          <ArrowLeft size={14} />
          <span>{isHi ? 'वापस जाएं' : 'Back to Bookings'}</span>
        </Link>

        <button
          onClick={() => window.print()}
          style={{ background: '#fb792b', color: '#fff', border: 'none', padding: '9px 18px', borderRadius: '6px', fontSize: '13px', fontWeight: 800, cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px' }}
        >
          <Printer size={15} />
          <span>{isHi ? 'टिकट प्रिंट / डाउनलोड करें' : 'Print / Download ERS Ticket'}</span>
        </button>
      </div>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '60px', color: '#213d77', fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px' }}>
          <Loader2 size={24} className="animate-spin text-blue-700" />
          <span>{isHi ? 'आधिकारिक ई-टिकट लोड हो रहा है...' : 'Loading official Electronic Reservation Slip...'}</span>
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
