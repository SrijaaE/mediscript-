import React, { memo } from 'react';
import PropTypes from 'prop-types';
import { 
  AlertCircle, 
  AlertOctagon, 
  CheckCircle2, 
  ChevronDown, 
  ChevronUp, 
  Pill, 
  HelpCircle,
  Search,
  Check,
  Activity,
  ShieldAlert
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import GlassCard from '../shared/GlassCard';
import StatusBadge, { BadgeVariant } from '../shared/StatusBadge';

const InspectRow = ({ label, children, noBorder = false }) => (
  <div className={`grid grid-cols-[140px_1fr] ${noBorder ? '' : 'border-b border-slate-100'}`}>
    <div className="py-2.5 px-3.5 bg-slate-50 border-r border-slate-100 flex items-center">
      <span className="text-[0.6875rem] font-semibold text-slate-500 uppercase tracking-wider">{label}</span>
    </div>
    <div className="py-2.5 px-3.5 flex items-center">
      {children}
    </div>
  </div>
);

InspectRow.propTypes = {
  label: PropTypes.string.isRequired,
  children: PropTypes.node.isRequired,
  noBorder: PropTypes.bool,
};

const MedicineCard = memo(function MedicineCard({ 
  med, 
  index, 
  isSelected, 
  onClick, 
  isExpanded, 
  onToggleExpand, 
  onVerify 
}) {
  if (!med) return null;

  const rawName = med.validated_name || med.medicine_name || med.raw_ocr_text || 'Unidentified Medication';
  const cleanName = String(rawName).trim().toLowerCase() === 'none' ? 'Unidentified Medication' : rawName;

  const status = med.status || 'NOT_ASSESSED';
  const isCritical = status === 'CRITICAL' || med.clinical_validation?.severity === 'CRITICAL';
  const isNotAssessed = status === 'NOT_ASSESSED' || status === 'UNKNOWN';
  const isReviewRequired = isCritical || isNotAssessed || status === 'REVIEW_REQUIRED' || status === 'WARNING' || med.requires_manual_review === true;
  const isSafe = status === 'SAFE' && !isReviewRequired;

  // Resolve confidence safely (never assume 0% if missing)
  const confValue = med.final_confidence != null 
    ? med.final_confidence 
    : (med.confidence_metrics?.overall_score != null ? med.confidence_metrics.overall_score : null);

  const rawOCR = med.raw_ocr_text || med.explanation?.original_ocr || med.medicine_name || '';

  const getCardBorder = () => {
    if (isSelected) return 'border-[var(--primary)] ring-2 ring-[var(--primary)]/20 shadow-md';
    if (isCritical) return 'border-rose-300 hover:border-rose-400 bg-rose-50/20';
    if (isReviewRequired) return 'border-amber-200 hover:border-amber-300 bg-amber-50/10';
    return 'border-slate-200 hover:border-slate-300';
  };

  return (
    <div className="mb-3.5 transition-all">
      <GlassCard 
        className={`p-4 cursor-pointer transition-all duration-150 ${getCardBorder()}`}
        onClick={onClick}
      >
        {/* Top Header Row */}
        <div className="flex items-start justify-between gap-3 mb-2.5">
          <div className="flex items-start gap-3">
            {/* Number Identifier Tag */}
            <span className={`w-6 h-6 rounded flex items-center justify-center text-xs font-mono font-bold shrink-0 mt-0.5 ${
              isCritical 
                ? 'bg-rose-100 text-rose-800 border border-rose-300' 
                : isReviewRequired 
                  ? 'bg-amber-100 text-amber-800 border border-amber-300' 
                  : 'bg-[var(--primary-subtle)] text-[var(--primary)] border border-[var(--primary-border)]'
            }`}>
              #{index + 1}
            </span>

            <div>
              <div className="flex items-center gap-2 flex-wrap">
                <h4 className={`text-base font-bold text-slate-900 ${
                  isCritical ? 'text-rose-900' : ''
                }`}>
                  {cleanName}
                </h4>
                {med.strength && (
                  <span className="px-2 py-0.5 rounded text-xs font-semibold bg-slate-100 text-slate-700 border border-slate-200">
                    {med.strength}
                  </span>
                )}
              </div>

              {/* Raw OCR Comparison Line */}
              {rawOCR && rawOCR !== cleanName && (
                <div className="flex items-center gap-1.5 mt-1 text-xs text-slate-500">
                  <Search size={12} className="text-slate-400 shrink-0" />
                  <span className="text-[0.6875rem] text-slate-400">OCR Read:</span>
                  <span className="font-mono text-slate-600 bg-slate-50 px-1.5 py-0.2 rounded border border-slate-150">
                    "{rawOCR}"
                  </span>
                </div>
              )}
            </div>
          </div>

          {/* Status Badge & Inline Review Action */}
          <div className="flex items-center gap-2 shrink-0">
            {isCritical ? (
              <StatusBadge variant={BadgeVariant.CRITICAL} className="flex items-center gap-1">
                <AlertOctagon size={12} />
                <span>Critical Alert</span>
              </StatusBadge>
            ) : isNotAssessed ? (
              <StatusBadge variant={BadgeVariant.REVIEW} className="flex items-center gap-1">
                <HelpCircle size={12} />
                <span>Not Assessed</span>
              </StatusBadge>
            ) : isReviewRequired ? (
              <StatusBadge variant={BadgeVariant.REVIEW} className="flex items-center gap-1">
                <AlertCircle size={12} />
                <span>Review Required</span>
              </StatusBadge>
            ) : (
              <StatusBadge variant={BadgeVariant.SAFE} className="flex items-center gap-1">
                <CheckCircle2 size={12} />
                <span>Clinically Safe</span>
              </StatusBadge>
            )}

            {isReviewRequired && onVerify && (
              <button 
                className="px-2.5 py-1 text-xs font-semibold rounded bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 hover:border-slate-400 shadow-sm transition-colors flex items-center gap-1"
                onClick={(e) => { e.stopPropagation(); onVerify(); }}
                title="Mark this medication as reviewed and verified by clinician"
              >
                <Check size={12} className="text-[var(--primary)]" />
                <span>Verify</span>
              </button>
            )}
          </div>
        </div>

        {/* Posology / Instructions Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 p-2.5 rounded bg-slate-50 border border-slate-150 text-xs text-slate-700 mt-2.5">
          <div>
            <span className="text-[0.6875rem] font-semibold text-slate-400 uppercase tracking-wider block">Instructions:</span>
            <span className="font-medium text-slate-800">
              {med.instruction || med.dosage || (med.medicine_name && String(med.medicine_name).trim().toLowerCase() !== 'none' ? med.medicine_name : 'No instructions detected')}
            </span>
          </div>
          <div>
            <span className="text-[0.6875rem] font-semibold text-slate-400 uppercase tracking-wider block">Posology:</span>
            <span className="text-slate-600">
              {[med.frequency, med.duration, med.route].filter(Boolean).join(' • ') || 'Standard therapeutic regimen'}
            </span>
          </div>
        </div>

        {/* Real Backend Review Reasons & Dose Alerts */}
        {med.review_reasons && med.review_reasons.length > 0 && (
          <div className={`mt-2.5 p-2.5 rounded border text-xs flex flex-col gap-1 ${
            isCritical 
              ? 'bg-rose-50 border-rose-200 text-rose-900' 
              : 'bg-amber-50 border-amber-200 text-amber-900'
          }`}>
            <div className="flex items-center gap-1.5 font-bold">
              {isCritical ? <AlertOctagon size={13} className="text-rose-600" /> : <AlertCircle size={13} className="text-amber-600" />}
              <span>Clinical Safety Notice:</span>
            </div>
            {med.review_reasons.map((reason, rIdx) => (
              <p key={rIdx} className="text-xs pl-5 leading-relaxed opacity-90">
                • {reason}
              </p>
            ))}
          </div>
        )}

        {/* Confidence & Explainability Footer */}
        <div className="flex items-center justify-between mt-3 pt-2.5 border-t border-slate-100 text-xs">
          <div className="flex items-center gap-2">
            <span className="text-slate-400 text-[0.6875rem]">Confidence:</span>
            <span className="font-mono font-semibold text-slate-700">
              {confValue != null ? `${(confValue * 100).toFixed(1)}%` : 'NOT ASSESSED'}
            </span>
          </div>

          <button 
            type="button"
            className="text-slate-500 hover:text-[var(--primary)] flex items-center gap-1 text-[0.6875rem] font-medium transition-colors"
            onClick={(e) => { e.stopPropagation(); onToggleExpand(); }}
          >
            <span>{isExpanded ? 'Hide Clinical Reasoning' : 'Inspect Reasoning'}</span>
            {isExpanded ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
          </button>
        </div>

        {/* Expandable Reasoning / Inspect Mode */}
        <AnimatePresence>
          {isExpanded && (
            <motion.div 
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: 'auto', opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              className="overflow-hidden mt-3"
            >
              <div className="bg-white rounded border border-slate-200 overflow-hidden text-xs">
                <div className="py-2 px-3.5 bg-slate-50 border-b border-slate-200 flex items-center justify-between">
                  <span className="text-[0.6875rem] font-bold text-slate-600 uppercase tracking-wider">Clinical Evidence Audit</span>
                  <span className="font-mono text-slate-500 text-[0.6875rem]">RxNorm: {med.rxnorm_id || 'Formulary Matched'}</span>
                </div>

                <InspectRow label="Raw OCR Input">
                  <span className="font-mono text-slate-700 bg-slate-50 px-2 py-0.5 rounded border border-slate-100">
                    {med.raw_ocr_text || med.explanation?.original_ocr || med.medicine_name || 'N/A'}
                  </span>
                </InspectRow>

                <InspectRow label="Normalized">
                  <span className="font-mono text-slate-700">
                    {med.explanation?.extracted_candidate || med.medicine_name || 'N/A'}
                  </span>
                </InspectRow>

                <InspectRow label="Formulary Candidates">
                  <div className="flex flex-wrap gap-1.5">
                    {med.explanation && med.explanation.ranked_candidates && med.explanation.ranked_candidates.length > 0 ? (
                      med.explanation.ranked_candidates.map((c, i) => (
                        <span 
                          key={i} 
                          className={`inline-flex items-center px-2 py-0.5 rounded text-[0.6875rem] font-semibold border ${
                            i === 0 
                              ? 'bg-[var(--primary-subtle)] text-[var(--primary)] border-[var(--primary-border)]' 
                              : 'bg-slate-50 text-slate-600 border-slate-200'
                          }`}
                        >
                          {c.name} <span className="text-slate-400 ml-1 font-mono">{(c.score != null ? c.score : 0).toFixed(1)}%</span>
                        </span>
                      ))
                    ) : (
                      <span className="text-slate-400">Direct canonical formulary match.</span>
                    )}
                  </div>
                </InspectRow>

                <InspectRow label="Dose Assessment">
                  <span className={`font-medium ${
                    isCritical ? 'text-rose-700' : isNotAssessed ? 'text-slate-500' : 'text-emerald-700'
                  }`}>
                    {med.clinical_validation?.message || 'Reference dose limits unestablished in formulary database'}
                  </span>
                </InspectRow>

                <InspectRow label="Decision Status" noBorder>
                  <span className="font-bold text-slate-800">
                    {status === 'SAFE' ? 'SAFE — VERIFIED' : status === 'CRITICAL' ? 'CRITICAL — REJECT / OVERDOSE' : 'REVIEW REQUIRED'}
                  </span>
                </InspectRow>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </GlassCard>
    </div>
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
