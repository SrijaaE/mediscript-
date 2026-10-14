import React, { useState } from 'react';
import PropTypes from 'prop-types';
import { motion, AnimatePresence } from 'framer-motion';
import { FileDown, FileText, ShieldCheck } from 'lucide-react';

export default function PDFPreviewPanel({ result, onExport }) {
  const [isExporting, setIsExporting] = useState(false);
  const [showPreview, setShowPreview] = useState(false);

  if (!result || !result.data || !result.data.medicines) return null;

  const medicines = result.data.medicines;
  const hasCritical = medicines.some(
    m => m.status === 'CRITICAL' || m.clinical_validation?.severity === 'CRITICAL'
  );
  const hasUnreviewed = medicines.some(
    m => m.requires_manual_review || m.status !== 'SAFE'
  );

  const canExportVerified = !hasCritical && !hasUnreviewed;

  const handleExportDraft = async () => {
    setIsExporting(true);
    try {
      await onExport(false);
    } finally {
      setIsExporting(false);
    }
  };

  const handleExportVerified = async () => {
    if (!canExportVerified) return;
    setIsExporting(true);
    try {
      await onExport(true);
    } finally {
      setIsExporting(false);
    }
  };

  const patientName = result.patient_name || result.data?.extensions?.patient_name || 'UNSPECIFIED';
  const doctorName = result.doctor_name || result.data?.extensions?.doctor_name || 'UNSPECIFIED';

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
          <h4 className="font-bold text-lg mb-1">Prescription Export</h4>
          <p className="text-sm text-muted">
            {hasCritical 
              ? 'Critical safety alerts prevent clinical dispensing. Export draft for review only.'
              : hasUnreviewed 
                ? 'Prescription contains unreviewed entries. Output will be generated as a transcription draft.'
                : 'All medications verified safe. Ready for clinician export.'}
          </p>
        </div>
        
        <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
          <button className="btn-outline" onClick={() => setShowPreview(!showPreview)}>
            <FileText size={18} />
            {showPreview ? 'Hide Preview' : 'Show Draft Preview'}
          </button>
          
          <button 
            className="btn-outline" 
            onClick={handleExportDraft} 
            disabled={isExporting}
            title="Download transcription draft with clinician review notes"
          >
            {isExporting ? <span className="animate-spin">⏳</span> : <FileDown size={18} />}
            Export Transcription Draft
          </button>

          <button 
            className="btn-primary" 
            onClick={handleExportVerified} 
            disabled={isExporting || !canExportVerified} 
            style={{ 
              opacity: canExportVerified ? 1 : 0.45, 
              cursor: canExportVerified ? 'pointer' : 'not-allowed' 
            }}
            title={canExportVerified 
              ? "Export officially verified prescription" 
              : "Disabled: Unreviewed items or critical alerts present. Review and approve each item first."}
          >
            <ShieldCheck size={18} />
            Export Clinician Verified PDF
          </button>
        </div>
      </div>

      {/* Visual PDF Preview Layer */}
      <AnimatePresence>
        {showPreview && (
          <motion.div 
            initial={{ height: 0 }} animate={{ height: 'auto' }} exit={{ height: 0 }}
            style={{ background: '#f1f5f9', borderTop: '1px solid var(--panel-border)', padding: '2rem', display: 'flex', justifyContent: 'center', overflow: 'hidden' }}
          >
            {/* A4 Paper Simulation */}
            <div style={{ 
              background: '#ffffff', 
              width: '100%', 
              maxWidth: '650px', 
              borderRadius: '4px', 
              padding: '2.5rem 2rem', 
              color: '#1e293b', 
              border: '1px solid #cbd5e1',
              boxShadow: '0 4px 16px -2px rgba(0,0,0,0.08), 0 2px 6px -2px rgba(0,0,0,0.04)', 
              position: 'relative' 
            }}>
              
              {/* Header Banner */}
              <div style={{ borderBottom: '2px solid #cbd5e1', paddingBottom: '1rem', marginBottom: '1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                  <h2 style={{ fontSize: '1.35rem', fontWeight: 800, color: '#0f172a', margin: 0 }}>
                    MediScript AI - Prescription Transcription Draft
                  </h2>
                  <p style={{ fontSize: '0.75rem', fontWeight: 700, color: hasUnreviewed ? '#dc2626' : '#16a34a', marginTop: '4px' }}>
                    {hasUnreviewed 
                      ? 'STATUS: UNVERIFIED DRAFT — REQUIRES CLINICIAN REVIEW' 
                      : 'STATUS: CLINICIAN VERIFIED'}
                  </p>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <p style={{ fontSize: '0.8rem', color: '#0f172a', fontWeight: 600 }}>Date: {new Date().toLocaleDateString()}</p>
                  <p style={{ fontSize: '0.75rem', color: '#64748b' }}>Doctor: {doctorName}</p>
                  <p style={{ fontSize: '0.75rem', color: '#64748b' }}>Patient: {patientName}</p>
                </div>
              </div>

              {/* Medicines Table */}
              <div style={{ minHeight: '220px' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.825rem' }}>
                  <thead>
                    <tr style={{ borderBottom: '2px solid #e2e8f0', color: '#475569', textAlign: 'left' }}>
                      <th style={{ padding: '0.5rem 0' }}>Medicine & Raw Input</th>
                      <th style={{ padding: '0.5rem 0' }}>Strength</th>
                      <th style={{ padding: '0.5rem 0' }}>Clinical Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {medicines.map((med, i) => {
                      const rawName = med.validated_name || med.medicine_name || med.raw_ocr_text || 'Unidentified Medication';
                      const cleanName = String(rawName).trim().toLowerCase() === 'none' ? 'Unidentified Medication' : rawName;
                      const status = med.status || 'NOT_ASSESSED';
                      const isMedCrit = status === 'CRITICAL' || med.clinical_validation?.severity === 'CRITICAL';
                      const isMedUnrev = isMedCrit || status !== 'SAFE' || med.requires_manual_review;
                      const rawOCR = med.raw_ocr_text || med.explanation?.original_ocr || med.medicine_name;

                      return (
                        <tr key={i} style={{ borderBottom: '1px solid #f1f5f9', verticalAlign: 'top' }}>
                          <td style={{ padding: '0.75rem 0', maxWidth: '280px' }}>
                            <div style={{ fontWeight: 700, color: '#0f172a' }}>{cleanName}</div>
                            {rawOCR && rawOCR !== cleanName && (
                              <div style={{ fontSize: '0.7rem', color: '#64748b', fontStyle: 'italic' }}>
                                Raw OCR: "{rawOCR}"
                              </div>
                            )}
                            {med.review_reasons && med.review_reasons.length > 0 && (
                              <div style={{ fontSize: '0.7rem', color: isMedCrit ? '#b91c1c' : '#c2410c', marginTop: '2px' }}>
                                ! {med.review_reasons[0]}
                              </div>
                            )}
                          </td>
                          <td style={{ padding: '0.75rem 0' }}>{med.strength || '-'}</td>
                          <td style={{ padding: '0.75rem 0' }}>
                            <span style={{ 
                              fontSize: '0.7rem', 
                              fontWeight: 700,
                              padding: '2px 6px',
                              borderRadius: '3px',
                              background: isMedCrit ? '#fee2e2' : isMedUnrev ? '#fef3c7' : '#dcfce7',
                              color: isMedCrit ? '#991b1b' : isMedUnrev ? '#92400e' : '#166534'
                            }}>
                              {status}
                            </span>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>

              {/* Genuine Clinician Sign-off Block (replaces fake digital signature) */}
              <div style={{ marginTop: '2rem', borderTop: '1px solid #e2e8f0', paddingTop: '1rem', display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', color: '#475569' }}>
                <div style={{ width: '48%' }}>
                  <p style={{ margin: '0 0 0.5rem 0', fontWeight: 600 }}>Reviewing Clinician Sign-off:</p>
                  <p style={{ margin: '0 0 0.25rem 0' }}>Print Name: ________________________________</p>
                  <p style={{ margin: '0' }}>License #: _________________________________</p>
                </div>
                <div style={{ width: '48%', textAlign: 'right' }}>
                  <p style={{ margin: '0 0 0.5rem 0', fontWeight: 600 }}>Verification:</p>
                  <p style={{ margin: '0 0 0.25rem 0' }}>Signature: _________________________________</p>
                  <p style={{ margin: '0' }}>Date: _____________________________________</p>
                </div>
              </div>

              {/* Watermark */}
              {hasUnreviewed ? (
                <div style={{ 
                  position: 'absolute', top: '50%', left: '50%', 
                  transform: 'translate(-50%, -50%) rotate(-35deg)', 
                  fontSize: '2.5rem', fontWeight: 900, 
                  color: 'rgba(239, 68, 68, 0.06)', 
                  whiteSpace: 'nowrap', pointerEvents: 'none', 
                  border: '4px solid rgba(239, 68, 68, 0.08)', 
                  borderRadius: '0.5rem', padding: '0.75rem 1.5rem',
                  textTransform: 'uppercase'
                }}>
                  DRAFT - NOT VERIFIED FOR DISPENSING
                </div>
              ) : (
                <div style={{ 
                  position: 'absolute', top: '50%', left: '50%', 
                  transform: 'translate(-50%, -50%) rotate(-35deg)', 
                  fontSize: '2.5rem', fontWeight: 900, 
                  color: 'rgba(16, 185, 129, 0.06)', 
                  whiteSpace: 'nowrap', pointerEvents: 'none', 
                  border: '4px solid rgba(16, 185, 129, 0.08)', 
                  borderRadius: '0.5rem', padding: '0.75rem 1.5rem',
                  textTransform: 'uppercase'
                }}>
                  CLINICIAN VERIFIED
                </div>
              )}

              {/* Disclaimer */}
              <div style={{ marginTop: '1.5rem', textAlign: 'center', fontSize: '0.65rem', color: '#94a3b8' }}>
                AI TRANSCRIPTION DRAFT — NOT CERTIFIED FOR CLINICAL DISPENSING WITHOUT MANUAL REVIEW.
              </div>

            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}

PDFPreviewPanel.propTypes = {
  result: PropTypes.shape({
    patient_name: PropTypes.string,
    doctor_name: PropTypes.string,
    data: PropTypes.shape({
      medicines: PropTypes.array,
      extensions: PropTypes.object
    })
  }),
  onExport: PropTypes.func.isRequired
};
