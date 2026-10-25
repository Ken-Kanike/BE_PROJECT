'use client';

import React, { useState } from 'react';
import Script from 'next/script';
import { Bot, Sparkles } from 'lucide-react';
import { LanguageProvider, useLanguage } from '../../context/LanguageContext';
import { IRCTCTopUtilityBar } from './IRCTCTopUtilityBar';
import { IRCTCHeader } from './IRCTCHeader';
import { IRCTCFooter } from './IRCTCFooter';
import { MasterCopilotDrawer } from '../copilot/MasterCopilotDrawer';
import { DocumentDropModal } from '../copilot/DocumentDropModal';
import { RazorpayCheckoutModal } from '../copilot/RazorpayCheckoutModal';
import { useUIRemoteControl } from '../../hooks/useUIRemoteControl';

const IRCTCAppShellInner: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { language, setLanguage, t } = useLanguage();
  const [isCopilotOpen, setIsCopilotOpen] = useState(false);
  const [isDropModalOpen, setIsDropModalOpen] = useState(false);
  const [dropTitle, setDropTitle] = useState('Concession ID Verification Required');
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
    <div className="irctc-app-root">
      <Script src="https://checkout.razorpay.com/v1/checkout.js" strategy="lazyOnload" />

      {/* Top Utility Bar */}
      <IRCTCTopUtilityBar />

      {/* Main Header & Navbar */}
      <IRCTCHeader onToggleCopilot={() => setIsCopilotOpen(!isCopilotOpen)} />

      {/* Main Page Body */}
      <main className="irctc-main-content">
        {children}
      </main>

      {/* Official Footer */}
      <IRCTCFooter />

      {/* Floating Copilot Quick Button */}
      <div
        className="floating-copilot-badge"
        onClick={() => setIsCopilotOpen(true)}
        role="button"
        tabIndex={0}
        aria-label="Open IRCTC Saarthi Copilot"
      >
        <Bot size={18} />
        <span>{t('copilotBtnText')}</span>
      </div>

      {/* Slide-over Copilot Drawer */}
      <MasterCopilotDrawer
        isOpen={isCopilotOpen}
        onClose={() => setIsCopilotOpen(false)}
        language={language}
        onLanguageChange={(l: any) => setLanguage(l)}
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
          alert(`Document attached successfully: ${name}`);
        }}
      />

      {/* In-App Razorpay Checkout Modal */}
      <RazorpayCheckoutModal
        isOpen={isCheckoutOpen}
        onClose={() => setIsCheckoutOpen(false)}
        trainNumber={checkoutTrainNo}
      />
    </div>
  );
};

export const IRCTCAppShell: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  return (
    <LanguageProvider>
      <IRCTCAppShellInner>{children}</IRCTCAppShellInner>
    </LanguageProvider>
  );
};
