'use client';

import React, { useState } from 'react';
import Script from 'next/script';
import { IRCTCTopUtilityBar } from './IRCTCTopUtilityBar';
import { IRCTCHeader } from './IRCTCHeader';
import { IRCTCFooter } from './IRCTCFooter';
import { MasterCopilotDrawer } from '../copilot/MasterCopilotDrawer';
import { DocumentDropModal } from '../copilot/DocumentDropModal';
import { RazorpayCheckoutModal } from '../copilot/RazorpayCheckoutModal';
import { useUIRemoteControl } from '../../hooks/useUIRemoteControl';

export const IRCTCAppShell: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [isCopilotOpen, setIsCopilotOpen] = useState(false);
  const [language, setLanguage] = useState('hi');
  const [isDropModalOpen, setIsDropModalOpen] = useState(false);
  const [dropTitle, setDropTitle] = useState('दिव्यांगजन / रियायत प्रमाण पत्र अपलोड करें');
  const [isCheckoutOpen, setIsCheckoutOpen] = useState(false);
  const [checkoutTrainNo, setCheckoutTrainNo] = useState('12951');

  // Autonomous UI Remote Control Hook
  useUIRemoteControl(
    (docType) => {
      setDropTitle(docType ? `${docType} Verification Required` : 'Concession Document Required');
      setIsDropModalOpen(true);
    },
    (trainNo) => {
      if (trainNo) setCheckoutTrainNo(trainNo);
      setIsCheckoutOpen(true);
    }
  );

  return (
    <>
      <Script src="https://checkout.razorpay.com/v1/checkout.js" strategy="lazyOnload" />

      {/* Top Utility Bar */}
      <IRCTCTopUtilityBar
        currentLanguage={language}
        onLanguageChange={(l) => setLanguage(l)}
      />

      {/* Main Header & Navbar */}
      <IRCTCHeader onToggleCopilot={() => setIsCopilotOpen(!isCopilotOpen)} />

      {/* Main Page Body */}
      <main style={{ flex: 1 }}>
        {children}
      </main>

      {/* Official Footer */}
      <IRCTCFooter />

      {/* Floating Copilot Quick Button */}
      <div
        className="floating-copilot-badge"
        onClick={() => setIsCopilotOpen(true)}
      >
        <span>🤖</span>
        <span>सारथी Copilot</span>
      </div>

      {/* Slide-over Copilot Drawer */}
      <MasterCopilotDrawer
        isOpen={isCopilotOpen}
        onClose={() => setIsCopilotOpen(false)}
        language={language}
        onLanguageChange={(l) => setLanguage(l)}
        onOpenDocumentDrop={() => setIsDropModalOpen(true)}
        onOpenCheckout={(tNo) => {
          if (tNo) setCheckoutTrainNo(tNo);
          setIsCheckoutOpen(true);
        }}
      />

      {/* In-App Document Drop Modal */}
      <DocumentDropModal
        isOpen={isDropModalOpen}
        onClose={() => setIsDropModalOpen(false)}
        title={dropTitle}
        onUploadSuccess={(url, name) => {
          alert(`✅ प्रमाण पत्र सफलतापूर्वक संलग्न किया गया: ${name}`);
        }}
      />

      {/* In-App Razorpay Checkout Modal */}
      <RazorpayCheckoutModal
        isOpen={isCheckoutOpen}
        onClose={() => setIsCheckoutOpen(false)}
        trainNumber={checkoutTrainNo}
      />
    </>
  );
};
