'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';

export interface UIAction {
  action: 'NAVIGATE' | 'FORM_AUTOFILL' | 'POPUP_DOCUMENT_DROP' | 'TRIGGER_CHECKOUT_MODAL' | 'HIGHLIGHT';
  target_url?: string;
  form_id?: string;
  fields?: Record<string, any>;
  doc_type?: string;
  train_number?: string;
  selector?: string;
}

export function useUIRemoteControl(
  onOpenDocumentDrop?: (docType?: string) => void,
  onOpenCheckout?: (trainNo?: string) => void
) {
  const router = useRouter();

  useEffect(() => {
    const handleCopilotAction = (e: CustomEvent<UIAction[]>) => {
      const actions = e.detail;
      if (!Array.isArray(actions)) return;

      for (let act of actions) {
        if (act.action === 'NAVIGATE' && act.target_url) {
          router.push(act.target_url);
        } else if (act.action === 'POPUP_DOCUMENT_DROP') {
          if (onOpenDocumentDrop) onOpenDocumentDrop(act.doc_type);
        } else if (act.action === 'TRIGGER_CHECKOUT_MODAL') {
          if (onOpenCheckout) onOpenCheckout(act.train_number);
        } else if (act.action === 'FORM_AUTOFILL' && act.fields) {
          window.dispatchEvent(new CustomEvent('IRCTC_AUTOFILL_FORM', { detail: act.fields }));
        }
      }
    };

    window.addEventListener('COPILOT_UI_ACTIONS' as any, handleCopilotAction as any);
    return () => {
      window.removeEventListener('COPILOT_UI_ACTIONS' as any, handleCopilotAction as any);
    };
  }, [router, onOpenDocumentDrop, onOpenCheckout]);
}
