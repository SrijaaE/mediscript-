import React from 'react';
import { AlertCircle, CheckCircle, ChevronDown, ChevronUp, Pill } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export default function MedicineCard({ med, index, isSelected, onClick, isExpanded, onToggleExpand }) {
  const isReviewRequired = med.verification_required;
  
  // Visual Confidence Breakdown Math
  const ocrWeight = med.ocr_confidence * 0.4 * 100;
  const matchWeight = (med.match_score / 100) * 0.6 * 100;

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
              {med.validated_medicine || 'Unknown Medicine'}
            </h4>
            <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.25rem' }}>
              {med.strength && <span className="badge badge-info">{med.strength}</span>}
              {med.dosage_route && <span className="badge" style={{ background: 'rgba(255,255,255,0.1)' }}>{med.dosage_route}</span>}
            </div>
          </div>
        </div>
        
        <div style={{ textAlign: 'right' }}>
          {isReviewRequired ? (
            <div className="badge badge-review mb-1"><AlertCircle size={14} style={{ marginRight: '4px' }}/> Review Required</div>
          ) : (
            <div className="badge badge-safe mb-1"><CheckCircle size={14} style={{ marginRight: '4px' }}/> Clinically Safe</div>
          )}
        </div>
      </div>

      <div style={{ background: 'rgba(0,0,0,0.2)', padding: '0.75rem', borderRadius: 'var(--radius-sm)', marginTop: '1rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
          <span className="text-xs text-muted font-semibold uppercase">Parsed Instructions</span>
          <span className="text-sm font-medium">{med.expanded_text || med.raw_text}</span>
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
      
      {/* XAI Panel (Rendered inside the card when expanded) */}
      <AnimatePresence>
        {isExpanded && (
          <motion.div 
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            style={{ overflow: 'hidden', marginTop: '1rem' }}
          >
             <div style={{ background: 'var(--bg-color)', padding: '1rem', borderRadius: 'var(--radius-sm)', border: '1px solid var(--panel-border)' }}>
                <p className="text-xs font-mono text-muted mb-2">Original OCR: <span style={{ color: 'var(--critical)', textDecoration: 'line-through' }}>{med.raw_text}</span></p>
                <div style={{ paddingLeft: '1rem', borderLeft: '2px solid var(--panel-border)' }}>
                  <p className="text-xs font-mono text-info mb-1">↳ Prefix Stripped: {med.clean_text}</p>
                  <p className="text-xs font-mono text-safe">↳ RapidFuzz Match: {med.validated_medicine} (Score: {med.match_score.toFixed(1)})</p>
                </div>
             </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
