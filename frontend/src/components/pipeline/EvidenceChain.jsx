import React, { useState } from 'react';
import PropTypes from 'prop-types';
import { motion } from 'framer-motion';
import { 
  ArrowRight, 
  Search, 
  Cpu, 
  Database, 
  ShieldCheck, 
  AlertTriangle, 
  AlertOctagon, 
  HelpCircle,
  GitBranch
} from 'lucide-react';
import GlassCard from '../shared/GlassCard';
import SectionHeader from '../shared/SectionHeader';

export default function EvidenceChain({ result, isProcessing }) {
  const [selectedMedIdx, setSelectedMedIdx] = useState(0);

  if (isProcessing || !result || !result.data || !result.data.medicines) return null;

  const meds = result.data.medicines;
  const currentMed = meds[selectedMedIdx];
  if (!currentMed) return null;

  const rawName = currentMed.validated_name || currentMed.medicine_name || currentMed.raw_ocr_text || 'Unidentified Medication';
  const cleanName = String(rawName).trim().toLowerCase() === 'none' ? 'Unidentified Medication' : rawName;

  const status = currentMed.status || 'NOT_ASSESSED';
  const isCritical = status === 'CRITICAL' || currentMed.clinical_validation?.severity === 'CRITICAL';
  const isNotAssessed = status === 'NOT_ASSESSED' || status === 'UNKNOWN';
  const isReviewRequired = isCritical || isNotAssessed || currentMed.requires_manual_review;

  const rawOCR = currentMed.raw_ocr_text || currentMed.explanation?.original_ocr || currentMed.medicine_name || 'N/A';
  const normalizedCandidate = currentMed.explanation?.extracted_candidate || currentMed.medicine_name || 'N/A';
  const kbMatch = currentMed.explanation?.ranked_candidates?.[0]?.name || currentMed.backend_candidate || cleanName;

  let clinicalIcon = ShieldCheck;
  let clinicalColor = 'text-emerald-700';
  let clinicalBg = 'bg-emerald-50 border-emerald-200';
  let clinicalDetail = status;

  if (isCritical) {
    clinicalIcon = AlertOctagon;
    clinicalColor = 'text-rose-700';
    clinicalBg = 'bg-rose-50 border-rose-200';
    clinicalDetail = 'CRITICAL OVERDOSE';
  } else if (isNotAssessed) {
    clinicalIcon = HelpCircle;
    clinicalColor = 'text-slate-600';
    clinicalBg = 'bg-slate-50 border-slate-200';
    clinicalDetail = 'NOT ASSESSED';
  } else if (isReviewRequired) {
    clinicalIcon = AlertTriangle;
    clinicalColor = 'text-amber-700';
    clinicalBg = 'bg-amber-50 border-amber-200';
    clinicalDetail = status === 'WARNING' ? 'WARNING' : 'REVIEW REQUIRED';
  }

  const steps = [
    { 
      label: '1. Raw OCR Input', 
      icon: Search, 
      detail: rawOCR, 
      sub: currentMed.ocr_confidence != null ? `${(currentMed.ocr_confidence * 100).toFixed(1)}% OCR conf` : 'Raw Input',
      color: 'text-slate-800', 
      bg: 'bg-slate-50 border-slate-200' 
    },
    { 
      label: '2. Normalization & Tokens', 
      icon: Cpu, 
      detail: normalizedCandidate, 
      sub: currentMed.strength || 'No strength detected',
      color: 'text-[var(--primary)]', 
      bg: 'bg-[var(--primary-subtle)] border-[var(--primary-border)]' 
    },
    { 
      label: '3. Formulary Matching', 
      icon: Database, 
      detail: kbMatch, 
      sub: currentMed.validation_confidence != null ? `${(currentMed.validation_confidence * 100).toFixed(1)}% match` : 'Exact Match',
      color: 'text-slate-800', 
      bg: 'bg-slate-50 border-slate-200' 
    },
    { 
      label: '4. Clinical Safety Decision', 
      icon: clinicalIcon, 
      detail: clinicalDetail, 
      sub: currentMed.clinical_validation?.message || (status === 'SAFE' ? 'Verified Safe' : 'Requires Review'),
      color: clinicalColor, 
      bg: clinicalBg 
    }
  ];

  return (
    <div className="mb-4 flex flex-col">
      <SectionHeader 
        title="Deterministic Evidence Chain" 
        description="Inspect the exact four-stage reasoning path from raw image pixels to clinical safety decision"
      />
      
      <GlassCard className="p-4 bg-white border border-slate-200">
        
        {/* Medicine Selector Pills */}
        <div className="flex items-center gap-1.5 overflow-x-auto pb-3 mb-4 border-b border-slate-150">
          <span className="text-[0.6875rem] font-semibold text-slate-400 uppercase tracking-wider mr-1">Select:</span>
          {meds.map((m, i) => {
            const mName = m.validated_name || m.medicine_name || m.raw_ocr_text || `Item ${i+1}`;
            const cleanMName = String(mName).trim().toLowerCase() === 'none' ? `Item ${i+1}` : mName;
            const mCrit = m.status === 'CRITICAL' || m.clinical_validation?.severity === 'CRITICAL';
            
            return (
              <button
                key={i}
                onClick={() => setSelectedMedIdx(i)}
                className={`px-3 py-1 rounded text-xs font-semibold whitespace-nowrap transition-colors flex items-center gap-1.5 border ${
                  i === selectedMedIdx 
                    ? 'bg-[var(--primary)] text-white border-[var(--primary)] shadow-xs' 
                    : mCrit
                      ? 'bg-rose-50 text-rose-800 border-rose-300 hover:bg-rose-100'
                      : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100'
                }`}
              >
                {mCrit && <AlertOctagon size={12} />}
                <span>#{i+1}: {cleanMName}</span>
              </button>
            );
          })}
        </div>

        {/* The Chain Grid */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-2.5 items-stretch">
          {steps.map((step, idx) => {
            const Icon = step.icon;
            return (
              <div key={idx} className="relative flex flex-col">
                <div className={`p-3 rounded border flex flex-col h-full ${step.bg}`}>
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="text-[0.625rem] font-bold text-slate-500 uppercase tracking-wider">{step.label}</span>
                    <Icon size={14} className={step.color} />
                  </div>
                  <span className={`text-xs font-mono font-bold truncate ${step.color}`} title={step.detail}>
                    {step.detail}
                  </span>
                  <span className="text-[0.6875rem] text-slate-500 mt-1 line-clamp-2 leading-tight" title={step.sub}>
                    {step.sub}
                  </span>
                </div>
              </div>
            );
          })}
        </div>

      </GlassCard>
    </div>
  );
}

EvidenceChain.propTypes = {
  result: PropTypes.shape({
    data: PropTypes.shape({
      medicines: PropTypes.array
    })
  }),
  isProcessing: PropTypes.bool
};
