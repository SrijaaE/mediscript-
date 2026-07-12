import React, { memo } from 'react';
import { AlertCircle, CheckCircle, ChevronDown, ChevronUp, Pill } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const MedicineCard = memo(function MedicineCard({ med, index, isSelected, onClick, isExpanded, onToggleExpand, onVerify }) {
  const isReviewRequired = med.requires_manual_review;
  
  // Visual Confidence Breakdown Math
  const ocrWeight = med.ocr_confidence * 0.4 * 100;
  const matchWeight = (med.validation_confidence || 0) * 0.6 * 100;

  return (
    <motion.div 
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1 }}
      className="glass-panel"
      style={{ 
        padding: '1rem', 
        marginBottom: '1rem',
        cursor: 'pointer',
        border: isSelected ? '1px solid var(--primary)' : '1px solid var(--panel-border)',
        boxShadow: isSelected ? '0 0 10px var(--primary-glow)' : 'none'
      }}
      onClick={onClick}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <div style={{ background: isReviewRequired ? 'var(--review-glow)' : 'var(--safe-glow)', padding: '0.5rem', borderRadius: '50%' }}>
            <Pill size={20} className={isReviewRequired ? 'text-review' : 'text-safe'} />
          </div>
          <div>
            <h4 className="text-lg font-bold" style={{ textDecoration: isReviewRequired ? 'underline decoration-dotted var(--review)' : 'none' }}>
              {med.validated_name || 'Unknown Medicine'}
            </h4>
            <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.25rem' }}>
              {med.strength && <span className="badge badge-info">{med.strength}</span>}
            </div>
          </div>
        </div>
        
        <div style={{ textAlign: 'right' }}>
          {isReviewRequired ? (
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '0.5rem' }}>
              <div className="badge badge-review"><AlertCircle size={14} style={{ marginRight: '4px' }}/> Review Required</div>
              <button 
                className="btn-outline" 
                style={{ fontSize: '0.75rem', padding: '0.25rem 0.5rem', color: 'var(--safe)', borderColor: 'var(--safe)', background: 'transparent' }}
                onClick={(e) => { e.stopPropagation(); onVerify(); }}
              >
                Approve Manually
              </button>
            </div>
          ) : (
            <div className="badge badge-safe mb-1"><CheckCircle size={14} style={{ marginRight: '4px' }}/> Clinically Safe</div>
          )}
        </div>
      </div>

      <div style={{ background: 'rgba(0,0,0,0.2)', padding: '0.75rem', borderRadius: 'var(--radius-sm)', marginTop: '1rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
          <span className="text-xs text-muted font-semibold uppercase">Parsed Instructions</span>
          <span className="text-sm font-medium">{med.instruction || med.medicine_name}</span>
        </div>
      </div>
      
      {/* Visual Confidence Breakdown */}
      <div style={{ marginTop: '1rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
          <span className="text-xs text-muted">Confidence Breakdown</span>
          <span className="text-xs font-bold">{(med.final_confidence * 100).toFixed(1)}%</span>
        </div>
        <div style={{ width: '100%', height: '6px', background: 'var(--bg-color)', borderRadius: '3px', display: 'flex', overflow: 'hidden' }}>
          <div style={{ width: `${ocrWeight}%`, background: 'var(--primary)', height: '100%' }} title={`OCR: ${ocrWeight.toFixed(1)}%`} />
          <div style={{ width: `${matchWeight}%`, background: 'var(--safe)', height: '100%' }} title={`Match: ${matchWeight.toFixed(1)}%`} />
        </div>
      </div>
      
      {/* Expandable Reasoning Trigger */}
      <div 
        style={{ marginTop: '1rem', borderTop: '1px solid var(--panel-border)', paddingTop: '0.75rem', display: 'flex', justifyContent: 'center', color: 'var(--text-muted)' }}
        onClick={(e) => { e.stopPropagation(); onToggleExpand(); }}
      >
        <span className="text-xs font-semibold uppercase flex items-center gap-1 hover:text-primary transition-colors">
          {isExpanded ? 'Hide AI Reasoning' : 'View AI Reasoning'}
          {isExpanded ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
        </span>
      </div>
      
      {/* XAI Panel (Inspect Mode) */}
      <AnimatePresence>
        {isExpanded && (
          <motion.div 
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            style={{ overflow: 'hidden', marginTop: '1rem' }}
          >
             <div style={{ background: 'var(--bg-color)', borderRadius: 'var(--radius-sm)', border: '1px solid var(--panel-border)', overflow: 'hidden' }}>
                
                {/* Header */}
                <div style={{ padding: '0.75rem 1rem', background: 'rgba(255,255,255,0.02)', borderBottom: '1px solid var(--panel-border)', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <span className="text-xs font-bold text-muted uppercase tracking-wider">Inspect Medicine:</span>
                  <span className="text-sm font-semibold text-primary">{med.validated_name || med.medicine_name}</span>
                </div>

                {/* Body Grids */}
                <div style={{ display: 'grid', gridTemplateColumns: '150px 1fr', borderBottom: '1px solid var(--panel-border)' }}>
                  <div style={{ padding: '0.75rem 1rem', borderRight: '1px solid var(--panel-border)', background: 'rgba(0,0,0,0.2)' }}>
                    <span className="text-xs font-semibold text-muted">Raw OCR</span>
                  </div>
                  <div style={{ padding: '0.75rem 1rem' }}>
                    <span className="text-sm font-mono text-critical" style={{ textDecoration: 'line-through' }}>{med.explanation ? med.explanation.original_ocr : med.medicine_name}</span>
                  </div>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '150px 1fr', borderBottom: '1px solid var(--panel-border)' }}>
                  <div style={{ padding: '0.75rem 1rem', borderRight: '1px solid var(--panel-border)', background: 'rgba(0,0,0,0.2)' }}>
                    <span className="text-xs font-semibold text-muted">Normalized</span>
                  </div>
                  <div style={{ padding: '0.75rem 1rem' }}>
                    <span className="text-sm font-mono text-info">{med.explanation ? med.explanation.extracted_candidate : med.medicine_name}</span>
                  </div>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '150px 1fr', borderBottom: '1px solid var(--panel-border)' }}>
                  <div style={{ padding: '0.75rem 1rem', borderRight: '1px solid var(--panel-border)', background: 'rgba(0,0,0,0.2)' }}>
                    <span className="text-xs font-semibold text-muted">Candidates</span>
                  </div>
                  <div style={{ padding: '0.75rem 1rem', display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                    {med.explanation && med.explanation.ranked_candidates ? (
                      med.explanation.ranked_candidates.map((c, i) => (
                        <div key={i} className="badge" style={{ background: i === 0 ? 'var(--safe-glow)' : 'rgba(255,255,255,0.05)', color: i === 0 ? 'var(--safe)' : 'var(--text-muted)', border: `1px solid ${i === 0 ? 'var(--safe)' : 'var(--panel-border)'}` }}>
                          {c.name} <span style={{ opacity: 0.7, marginLeft: '4px' }}>{(c.score).toFixed(1)}%</span>
                        </div>
                      ))
                    ) : (
                      <span className="text-xs text-muted">No fuzzy matching required.</span>
                    )}
                  </div>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '150px 1fr', borderBottom: '1px solid var(--panel-border)' }}>
                  <div style={{ padding: '0.75rem 1rem', borderRight: '1px solid var(--panel-border)', background: 'rgba(0,0,0,0.2)' }}>
                    <span className="text-xs font-semibold text-muted">Knowledge Base</span>
                  </div>
                  <div style={{ padding: '0.75rem 1rem' }}>
                    <span className="text-sm font-semibold text-safe">Matched</span>
                  </div>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '150px 1fr', borderBottom: '1px solid var(--panel-border)' }}>
                  <div style={{ padding: '0.75rem 1rem', borderRight: '1px solid var(--panel-border)', background: 'rgba(0,0,0,0.2)' }}>
                    <span className="text-xs font-semibold text-muted">Clinical Check</span>
                  </div>
                  <div style={{ padding: '0.75rem 1rem' }}>
                    <span className={`text-sm font-semibold ${isReviewRequired ? 'text-review' : 'text-safe'}`}>
                      {isReviewRequired ? 'Manual Review' : 'Safe'}
                    </span>
                  </div>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '150px 1fr' }}>
                  <div style={{ padding: '0.75rem 1rem', borderRight: '1px solid var(--panel-border)', background: 'rgba(0,0,0,0.2)' }}>
                    <span className="text-xs font-semibold text-muted">Decision</span>
                  </div>
                  <div style={{ padding: '0.75rem 1rem' }}>
                    <span className="text-sm font-semibold" style={{ color: 'var(--text-main)' }}>{med.status || 'Verified'}</span>
                  </div>
                </div>

             </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
});

export default MedicineCard;
