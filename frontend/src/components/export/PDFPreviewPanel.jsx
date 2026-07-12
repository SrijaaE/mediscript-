import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { FileDown, Printer, FileText, FileSignature, CheckCircle2 } from 'lucide-react';

export default function PDFPreviewPanel({ result, onExport }) {
  const [isExporting, setIsExporting] = useState(false);
  const [showPreview, setShowPreview] = useState(false);

  if (!result || !result.data || !result.data.medicines) return null;

  const handleExport = async () => {
    setIsExporting(true);
    await onExport();
    setIsExporting(false);
  };

  const isHighRisk = result.data.medicines.some(m => m.requires_manual_review);

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-panel" 
      style={{ marginTop: '1.5rem', overflow: 'hidden' }}
    >
      {/* Header Bar */}
      <div style={{ padding: '1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '1px solid var(--panel-border)' }}>
        <div>
          <h4 className="font-bold text-lg mb-1">Finalize Prescription</h4>
          <p className="text-sm text-muted">Generate standardized hospital PDF from verified data.</p>
        </div>
        
        <div style={{ display: 'flex', gap: '1rem' }}>
          <button className="btn-outline" onClick={() => setShowPreview(!showPreview)}>
            <FileText size={18} />
            {showPreview ? 'Hide Preview' : 'Show Preview'}
          </button>
          <button className="btn-primary" onClick={handleExport} disabled={isExporting || isHighRisk} style={{ opacity: isHighRisk ? 0.5 : 1, cursor: isHighRisk ? 'not-allowed' : 'pointer' }}>
            {isExporting ? <span className="animate-spin">⏳</span> : <FileDown size={18} />}
            {isExporting ? 'Generating...' : 'Export Verified PDF'}
          </button>
        </div>
      </div>

      {/* Visual PDF Preview Layer */}
      <AnimatePresence>
        {showPreview && (
          <motion.div 
            initial={{ height: 0 }} animate={{ height: 'auto' }} exit={{ height: 0 }}
            style={{ background: 'rgba(0,0,0,0.3)', padding: '2rem', display: 'flex', justifyContent: 'center', overflow: 'hidden' }}
          >
            {/* Fake A4 Paper */}
            <div style={{ background: '#ffffff', width: '100%', maxWidth: '600px', borderRadius: '4px', padding: '3rem 2rem', color: '#1e293b', boxShadow: '0 10px 25px -5px rgba(0,0,0,0.5)', position: 'relative' }}>
              
              <div style={{ borderBottom: '2px solid #cbd5e1', paddingBottom: '1rem', marginBottom: '2rem', display: 'flex', justifyContent: 'space-between' }}>
                <div>
                  <h2 style={{ fontSize: '1.5rem', fontWeight: 800, color: '#0f172a', margin: 0 }}>MedScript General Hospital</h2>
                  <p style={{ fontSize: '0.875rem', color: '#64748b' }}>Digital Prescription Service</p>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <p style={{ fontSize: '0.875rem', color: '#0f172a', fontWeight: 600 }}>Date: {new Date().toLocaleDateString()}</p>
                  <p style={{ fontSize: '0.875rem', color: '#64748b' }}>Patient ID: MRN-{Math.floor(1000 + Math.random() * 9000)}</p>
                </div>
              </div>

              <div style={{ minHeight: '300px' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid #e2e8f0', color: '#64748b', textAlign: 'left' }}>
                      <th style={{ padding: '0.75rem 0' }}>Medicine</th>
                      <th style={{ padding: '0.75rem 0' }}>Strength</th>
                      <th style={{ padding: '0.75rem 0' }}>Instructions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.data.medicines.map((med, i) => (
                      <tr key={i} style={{ borderBottom: '1px solid #f1f5f9' }}>
                        <td style={{ padding: '1rem 0', fontWeight: 600 }}>{med.validated_name || med.medicine_name}</td>
                        <td style={{ padding: '1rem 0' }}>{med.strength || '-'}</td>
                        <td style={{ padding: '1rem 0', color: '#64748b' }}>{med.instruction || '-'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div style={{ marginTop: '3rem', display: 'flex', justifyContent: 'flex-end' }}>
                <div style={{ textAlign: 'center' }}>
                  <FileSignature size={32} style={{ color: '#94a3b8', margin: '0 auto 0.5rem auto' }} />
                  <div style={{ borderTop: '1px solid #94a3b8', width: '150px', paddingTop: '0.25rem', fontSize: '0.75rem', color: '#64748b' }}>
                    Digitally Signed
                  </div>
                </div>
              </div>

              {/* Verified Watermark */}
              {!isHighRisk && (
                <div style={{ position: 'absolute', top: '50%', left: '50%', transform: 'translate(-50%, -50%) rotate(-45deg)', fontSize: '5rem', fontWeight: 900, color: 'rgba(16, 185, 129, 0.05)', whiteSpace: 'nowrap', pointerEvents: 'none', border: '8px solid rgba(16, 185, 129, 0.05)', borderRadius: '1rem', padding: '1rem 2rem' }}>
                  VERIFIED SECURE
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
