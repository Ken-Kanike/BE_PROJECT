'use client';

import React, { useState, useRef } from 'react';
import { FileText, Upload, Loader2, AlertTriangle, X } from 'lucide-react';
import { useLanguage } from '../../context/LanguageContext';

interface DocumentDropModalProps {
  isOpen: boolean;
  onClose: () => void;
  title?: string;
  description?: string;
  onUploadSuccess: (fileUrl: string, fileName: string) => void;
}

export const DocumentDropModal: React.FC<DocumentDropModalProps> = ({
  isOpen,
  onClose,
  title,
  description,
  onUploadSuccess
}) => {
  const { language } = useLanguage();
  const isHi = language === 'hi';

  const defaultTitle = isHi ? 'दिव्यांगजन / रियायत प्रमाण पत्र अपलोड करें' : 'Upload Concession Certificate or ID Proof';
  const defaultDesc = isHi 
    ? 'कृपया अपना आधार कार्ड, वरिष्ठ नागरिक या दिव्यांगजन प्रमाण पत्र यहाँ खींचें या चुनें।' 
    : 'Drag and drop your Senior Citizen, Divyangjan, or Aadhaar certificate file here.';

  const displayTitle = title || defaultTitle;
  const displayDesc = description || defaultDesc;

  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  if (!isOpen) return null;

  const handleFile = async (file: File) => {
    if (!file) return;
    setErrorMsg('');
    setIsUploading(true);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('doc_type', 'CONCESSION_PROOF');

      const res = await fetch('http://127.0.0.1:8000/api/upload/document', {
        method: 'POST',
        body: formData
      });

      if (!res.ok) {
        throw new Error('Upload failed. Please check file format.');
      }

      const data = await res.json();
      setIsUploading(false);
      onUploadSuccess(data.file_url, data.original_filename);
      onClose();
    } catch (err: any) {
      setIsUploading(false);
      setErrorMsg(err.message || 'File upload failed');
    }
  };

  const onDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const onDragLeave = () => {
    setIsDragging(false);
  };

  const onDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  return (
    <div className="modal-overlay" role="dialog" aria-modal="true">
      <div className="modal-content">
        <div style={{ background: '#213d77', color: '#fff', padding: '16px 20px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div style={{ fontSize: '15px', fontWeight: 800, display: 'flex', alignItems: 'center', gap: '8px' }}>
            <FileText size={16} />
            <span>{displayTitle}</span>
          </div>
          <button 
            onClick={onClose} 
            style={{ background: 'transparent', border: 'none', color: '#fff', cursor: 'pointer', display: 'flex', alignItems: 'center' }}
            aria-label="Close modal"
          >
            <X size={18} />
          </button>
        </div>

        <div style={{ padding: '24px' }}>
          <p style={{ fontSize: '13px', color: '#475569', marginBottom: '16px', lineHeight: 1.5 }}>
            {displayDesc}
          </p>

          <div
            className={`drop-zone-box ${isDragging ? 'drag-over' : ''}`}
            onDragOver={onDragOver}
            onDragLeave={onDragLeave}
            onDrop={onDrop}
            onClick={() => fileInputRef.current?.click()}
          >
            <input
              type="file"
              ref={fileInputRef}
              style={{ display: 'none' }}
              accept=".jpg,.jpeg,.png,.pdf,.webp"
              onChange={(e) => e.target.files && handleFile(e.target.files[0])}
            />

            {isUploading ? (
              <div style={{ fontSize: '14px', color: '#213d77', fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px' }}>
                <Loader2 size={20} className="animate-spin text-blue-700" />
                <span>{isHi ? 'प्रमाण पत्र अपलोड हो रहा है...' : 'Uploading certificate...'}</span>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '6px' }}>
                <Upload size={32} style={{ color: '#213d77', marginBottom: '4px' }} />
                <div style={{ fontSize: '14px', fontWeight: 800, color: '#213d77' }}>
                  {isHi ? 'यहाँ फाइल खींचकर लाएं या चुनें' : 'Drag & drop file here or click to browse'}
                </div>
                <div style={{ fontSize: '12px', color: '#64748b' }}>
                  {isHi ? 'फोटो या PDF (अधिकतम 5 MB)' : 'Supports JPG, PNG, PDF (Up to 5 MB)'}
                </div>
              </div>
            )}
          </div>

          {errorMsg && (
            <div style={{ marginTop: '12px', color: '#dc2626', fontSize: '12px', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '6px' }}>
              <AlertTriangle size={14} />
              <span>{errorMsg}</span>
            </div>
          )}

          <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '18px' }}>
            <button
              onClick={onClose}
              style={{ background: '#e2e8f0', color: '#475569', border: 'none', padding: '8px 16px', borderRadius: '6px', fontSize: '13px', fontWeight: 700, cursor: 'pointer' }}
            >
              {isHi ? 'रद्द करें' : 'Cancel'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
