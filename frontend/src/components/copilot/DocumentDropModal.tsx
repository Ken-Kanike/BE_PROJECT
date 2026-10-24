'use client';

import React, { useState, useRef } from 'react';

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
  title = "दिव्यांगजन / रियायत प्रमाण पत्र अपलोड करें",
  description = "कृपया अपना आधार कार्ड, वरिष्ठ नागरिक या दिव्यांगजन प्रमाण पत्र यहाँ खींचें या चुनें।",
  onUploadSuccess
}) => {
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
    <div className="modal-overlay">
      <div className="modal-content">
        <div style={{ background: '#213d77', color: '#fff', padding: '16px 20px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div style={{ fontSize: '16px', fontWeight: 800 }}>📎 {title}</div>
          <button onClick={onClose} style={{ background: 'transparent', border: 'none', color: '#fff', fontSize: '18px', cursor: 'pointer' }}>✕</button>
        </div>

        <div style={{ padding: '24px' }}>
          <p style={{ fontSize: '13px', color: '#475569', marginBottom: '16px', lineHeight: 1.5 }}>
            {description}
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
              <div style={{ fontSize: '14px', color: '#213d77', fontWeight: 700 }}>
                ⏳ प्रमाण पत्र अपलोड हो रहा है...
              </div>
            ) : (
              <div>
                <div style={{ fontSize: '32px', marginBottom: '8px' }}>📁</div>
                <div style={{ fontSize: '14px', fontWeight: 800, color: '#213d77' }}>
                  यहाँ फाइल खींचकर लाएं (Drag & Drop)
                </div>
                <div style={{ fontSize: '12px', color: '#64748b', marginTop: '4px' }}>
                  या डिवाइस से फोटो / PDF चुनें (अधिकतम 5 MB)
                </div>
              </div>
            )}
          </div>

          {errorMsg && (
            <div style={{ marginTop: '12px', color: '#dc2626', fontSize: '12px', fontWeight: 600 }}>
              ⚠️ {errorMsg}
            </div>
          )}

          <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '18px' }}>
            <button
              onClick={onClose}
              style={{ background: '#e2e8f0', color: '#475569', border: 'none', padding: '8px 16px', borderRadius: '6px', fontSize: '13px', fontWeight: 700, cursor: 'pointer' }}
            >
              रद्द करें (Cancel)
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
