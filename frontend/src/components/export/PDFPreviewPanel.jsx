import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { FileDown, Printer, FileText } from 'lucide-react';

export default function PDFPreviewPanel({ result, onExport }) {
  const [isExporting, setIsExporting] = useState(false);

  if (!result) return null;

  const handleExport = async () => {
    setIsExporting(true);
    await onExport();
    setIsExporting(false);
  };

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-panel" 
      style={{ padding: '1.5rem', marginTop: '1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
        <div style={{ background: 'var(--bg-color)', padding: '1rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--panel-border)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
          <FileText size={32} className="text-muted" />
          <span className="text-xs font-mono text-muted mt-2">Rx_Final.pdf</span>
        </div>
        
        <div>
          <h4 className="font-bold text-lg mb-1">Finalize Prescription</h4>
          <p className="text-sm text-muted">Generate a standardized hospital PDF containing only verified data.</p>
        </div>
      </div>
      
      <div style={{ display: 'flex', gap: '1rem' }}>
        <button className="btn-outline" disabled={isExporting}>
          <Printer size={18} />
          Print
        </button>
        <button className="btn-primary" onClick={handleExport} disabled={isExporting}>
          {isExporting ? <span className="animate-spin">⏳</span> : <FileDown size={18} />}
          {isExporting ? 'Generating...' : 'Export Verified PDF'}
        </button>
      </div>
    </motion.div>
  );
}
