import React, { memo } from 'react';
import PropTypes from 'prop-types';
import { AlertCircle, CheckCircle, ChevronDown, ChevronUp, Pill } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import GlassCard from '../shared/GlassCard';
import StatusBadge, { BadgeVariant } from '../shared/StatusBadge';

// Subcomponent for repeated grid rows
const InspectRow = ({ label, children, noBorder = false }) => (
  <div className={`grid grid-cols-[150px_1fr] ${noBorder ? '' : 'border-b border-panel-border'}`}>
    <div className="py-3 px-4 border-r border-panel-border bg-black/20">
      <span className="text-xs font-semibold text-muted">{label}</span>
    </div>
    <div className="py-3 px-4 flex items-center">
      {children}
    </div>
  </div>
);

InspectRow.propTypes = {
  label: PropTypes.string.isRequired,
  children: PropTypes.node.isRequired,
  noBorder: PropTypes.bool,
};

const MedicineCard = memo(function MedicineCard({ med, index, isSelected, onClick, isExpanded, onToggleExpand, onVerify }) {
  if (!med) return null;

  const isReviewRequired = med.requires_manual_review;
  
  // Visual Confidence Breakdown Math
  const ocrWeight = (med.ocr_confidence || 0) * 0.4 * 100;
  const matchWeight = (med.validation_confidence || 0) * 0.6 * 100;

  return (
    <motion.div 
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1 }}
      className="mb-4"
    >
      <GlassCard 
        className={`p-4 cursor-pointer transition-all duration-200 ${isSelected ? 'border-primary shadow-[0_0_10px_var(--primary-glow)]' : ''}`}
        onClick={onClick}
      >
        <div className="flex justify-between items-start mb-2">
          <div className="flex items-center gap-3">
            <div className={`p-2 rounded-full ${isReviewRequired ? 'bg-review-glow' : 'bg-safe-glow'}`}>
              <Pill size={20} className={isReviewRequired ? 'text-review' : 'text-safe'} />
            </div>
            <div>
              <h4 className={`text-lg font-bold ${isReviewRequired ? 'underline decoration-dotted decoration-review' : ''}`}>
                {med.validated_name || med.medicine_name || 'Unknown Medicine'}
              </h4>
              <div className="flex gap-2 mt-1">
                {med.strength && <StatusBadge variant={BadgeVariant.INFO}>{med.strength}</StatusBadge>}
              </div>
            </div>
          </div>
          
          <div className="text-right flex flex-col items-end gap-2">
            {isReviewRequired ? (
              <>
                <StatusBadge variant={BadgeVariant.REVIEW}>
                  <AlertCircle size={14} className="mr-1 inline" /> Review Required
                </StatusBadge>
                <button 
                  className="text-xs px-2 py-1 text-safe border border-safe rounded-md hover:bg-safe/10 transition-colors"
                  onClick={(e) => { e.stopPropagation(); onVerify(); }}
                >
                  Approve Manually
                </button>
              </>
            ) : (
              <StatusBadge variant={BadgeVariant.SAFE}>
                <CheckCircle size={14} className="mr-1 inline" /> Clinically Safe
              </StatusBadge>
            )}
          </div>
        </div>

        <div className="bg-black/20 p-3 rounded-sm mt-4">
          <div className="flex justify-between items-center">
            <span className="text-xs text-muted font-semibold uppercase">Parsed Instructions</span>
            <span className="text-sm font-medium text-main">{med.instruction || med.medicine_name}</span>
          </div>
        </div>
        
        {/* Visual Confidence Breakdown */}
        <div className="mt-4">
          <div className="flex justify-between mb-1">
            <span className="text-xs text-muted">Confidence Breakdown</span>
            <span className="text-xs font-bold text-main">{((med.final_confidence || 0) * 100).toFixed(1)}%</span>
          </div>
          <div className="w-full h-1.5 bg-background rounded-full flex overflow-hidden">
            <div style={{ width: `${ocrWeight}%` }} className="bg-primary h-full" title={`OCR: ${ocrWeight.toFixed(1)}%`} />
            <div style={{ width: `${matchWeight}%` }} className="bg-safe h-full" title={`Match: ${matchWeight.toFixed(1)}%`} />
          </div>
        </div>
        
        {/* Expandable Reasoning Trigger */}
        <div 
          className="mt-4 pt-3 border-t border-panel-border flex justify-center text-muted"
          onClick={(e) => { e.stopPropagation(); onToggleExpand(); }}
        >
          <span className="text-xs font-semibold uppercase flex items-center gap-1 hover:text-primary transition-colors cursor-pointer">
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
              className="overflow-hidden mt-4"
            >
               <div className="bg-background rounded-sm border border-panel-border overflow-hidden">
                  
                  <div className="py-3 px-4 bg-white/5 border-b border-panel-border flex items-center gap-2">
                    <span className="text-xs font-bold text-muted uppercase tracking-wider">Inspect Medicine:</span>
                    <span className="text-sm font-semibold text-primary">{med.validated_name || med.medicine_name}</span>
                  </div>

                  <InspectRow label="Raw OCR">
                    <span className="text-sm font-mono text-critical line-through">
                      {med.explanation ? med.explanation.original_ocr : med.medicine_name}
                    </span>
                  </InspectRow>

                  <InspectRow label="Normalized">
                    <span className="text-sm font-mono text-info">
                      {med.explanation ? med.explanation.extracted_candidate : med.medicine_name}
                    </span>
                  </InspectRow>

                  <InspectRow label="Candidates">
                    <div className="flex flex-wrap gap-2">
                      {med.explanation && med.explanation.ranked_candidates ? (
                        med.explanation.ranked_candidates.map((c, i) => (
                          <div 
                            key={i} 
                            className={`inline-flex items-center px-2 py-1 border rounded-full text-xs font-semibold ${i === 0 ? 'bg-safe-glow text-safe border-safe' : 'bg-white/5 text-muted border-panel-border'}`}
                          >
                            {c.name} <span className="opacity-70 ml-1">{(c.score).toFixed(1)}%</span>
                          </div>
                        ))
                      ) : (
                        <span className="text-xs text-muted">No fuzzy matching required.</span>
                      )}
                    </div>
                  </InspectRow>

                  <InspectRow label="Knowledge Base">
                    <span className="text-sm font-semibold text-safe">Matched</span>
                  </InspectRow>

                  <InspectRow label="Clinical Check">
                    <span className={`text-sm font-semibold ${isReviewRequired ? 'text-review' : 'text-safe'}`}>
                      {isReviewRequired ? 'Manual Review' : 'Safe'}
                    </span>
                  </InspectRow>

                  <InspectRow label="Decision" noBorder>
                    <span className="text-sm font-semibold text-main">{med.status || 'Verified'}</span>
                  </InspectRow>

               </div>
            </motion.div>
          )}
        </AnimatePresence>
      </GlassCard>
    </motion.div>
  );
});

MedicineCard.propTypes = {
  med: PropTypes.object,
  index: PropTypes.number,
  isSelected: PropTypes.bool,
  onClick: PropTypes.func,
  isExpanded: PropTypes.bool,
  onToggleExpand: PropTypes.func,
  onVerify: PropTypes.func,
};

export default MedicineCard;
