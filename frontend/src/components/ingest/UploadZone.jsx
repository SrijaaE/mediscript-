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
      className={`glass-panel`}
      style={{ 
        padding: '4rem 2rem', 
        textAlign: 'center', 
        cursor: 'pointer',
        border: isDragging ? '2px dashed var(--primary)' : '2px dashed var(--panel-border)',
        background: isDragging ? 'var(--primary-glow)' : 'var(--panel-bg)',
        transition: 'all 0.2s ease-in-out',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '400px'
      }}
      onClick={() => fileInputRef.current.click()}
      onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={handleDrop}
    >
      <input type="file" ref={fileInputRef} onChange={handleChange} accept="image/*" style={{ display: 'none' }} />
      
      <div style={{ background: 'rgba(255,255,255,0.05)', padding: '1.5rem', borderRadius: '50%', marginBottom: '1.5rem' }}>
        <UploadCloud size={48} className="text-primary" />
      </div>
      
      <h3 className="text-xl font-bold mb-2">Upload Prescription Image</h3>
      <p className="text-muted text-sm" style={{ maxWidth: '300px', marginBottom: '2rem' }}>
        Drag and drop your file here, or click to browse. Supports JPG, PNG, and PDF.
      </p>
      
      <div style={{ display: 'flex', gap: '1rem', color: 'var(--text-muted)' }}>
        <FileImage size={20} />
        <span className="text-sm font-medium">Secure local processing. No cloud storage.</span>
      </div>
    </motion.div>
  );
}
