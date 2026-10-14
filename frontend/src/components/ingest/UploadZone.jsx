import React, { useRef, useState } from 'react';
import { UploadCloud, FileImage } from 'lucide-react';
import { motion } from 'framer-motion';

export default function UploadZone({ onFileSelect }) {
  const fileInputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      onFileSelect(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      onFileSelect(e.target.files[0]);
    }
  };

  return (
    <motion.div 
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="glass-panel"
      style={{ 
        padding: '3.5rem 2rem', 
        textAlign: 'center', 
        cursor: 'pointer',
        border: isDragging ? '2px dashed var(--primary)' : '2px dashed #cbd5e1',
        background: isDragging ? '#f0fdfa' : '#ffffff',
        transition: 'all 0.2s ease-in-out',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '380px'
      }}
      onClick={() => fileInputRef.current.click()}
      onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={handleDrop}
    >
      <input type="file" ref={fileInputRef} onChange={handleChange} accept="image/*" style={{ display: 'none' }} />
      
      <div style={{ background: '#e6f4f1', border: '1px solid #b2dfdb', padding: '1.25rem', borderRadius: '50%', marginBottom: '1.25rem' }}>
        <UploadCloud size={40} className="text-primary" />
      </div>
      
      <h3 className="text-xl font-bold mb-2 text-slate-900">Upload Prescription Document</h3>
      <p className="text-muted text-sm" style={{ maxWidth: '340px', marginBottom: '2rem', lineHeight: 1.5 }}>
        Drag and drop a prescription scan or photo here, or click to browse files. Supports PNG, JPG, and TIFF formats.
      </p>
      
      <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-md bg-slate-50 border border-slate-200 text-slate-600 text-xs font-medium">
        <FileImage size={15} className="text-primary" />
        <span>Local deterministic processing — Zero external cloud data transmission</span>
      </div>
    </motion.div>
  );
}
