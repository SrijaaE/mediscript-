import React, { useState } from 'react';
import PropTypes from 'prop-types';
import { motion, AnimatePresence } from 'framer-motion';
import { Link2, Search, Cpu, Database, ShieldCheck, AlertTriangle } from 'lucide-react';
import GlassCard from '../shared/GlassCard';
import SectionHeader from '../shared/SectionHeader';

export default function EvidenceChain({ result, isProcessing }) {
  const [selectedMedIdx, setSelectedMedIdx] = useState(0);

  if (isProcessing || !result || !result.data || !result.data.medicines) return null;

  const meds = result.data.medicines;
  const currentMed = meds[selectedMedIdx];
  if (!currentMed) return null;

  const steps = [
    { label: 'OCR Extraction', icon: Search, detail: currentMed.explanation?.original_ocr || currentMed.medicine_name, color: 'text-info', bg: 'bg-info/10' },
    { label: 'Normalization', icon: Cpu, detail: currentMed.explanation?.extracted_candidate || currentMed.medicine_name, color: 'text-primary', bg: 'bg-primary/10' },
    { label: 'KB Vector Search', icon: Database, detail: currentMed.explanation?.ranked_candidates?.[0]?.name || 'Direct Match', color: 'text-main', bg: 'bg-panel-border' },
    { label: 'Clinical Validation', icon: currentMed.requires_manual_review ? AlertTriangle : ShieldCheck, detail: currentMed.status || 'Verified', color: currentMed.requires_manual_review ? 'text-review' : 'text-safe', bg: currentMed.requires_manual_review ? 'bg-review-glow' : 'bg-safe-glow' }
  ];

  return (
    <div className="mb-6 flex flex-col">
      <SectionHeader title="Deterministic Evidence Chain" description="Trace the exact reasoning path for any detected medication." />
      
      <GlassCard className="p-4">
        
        {/* Selector */}
        <div className="flex gap-2 overflow-x-auto pb-4 mb-4 border-b border-panel-border">
          {meds.map((m, i) => (
            <button
              key={i}
              onClick={() => setSelectedMedIdx(i)}
              className={`px-3 py-1.5 rounded-full text-xs font-semibold whitespace-nowrap transition-colors ${i === selectedMedIdx ? 'bg-primary text-white' : 'bg-panel-border text-muted hover:text-main'}`}
            >
              {m.validated_name || m.medicine_name}
            </button>
          ))}
        </div>

        {/* The Chain */}
        <div className="flex flex-col md:flex-row items-center justify-between gap-2 px-2">
          {steps.map((step, idx) => {
            const Icon = step.icon;
            return (
              <React.Fragment key={idx}>
                <motion.div 
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: idx * 0.1 }}
                  className={`flex flex-col items-center justify-center p-4 rounded-md flex-1 w-full border border-panel-border ${step.bg}`}
                >
                  <Icon size={20} className={`${step.color} mb-2`} />
                  <span className="text-[0.65rem] uppercase font-bold text-muted tracking-wider mb-1 text-center">{step.label}</span>
                  <span className={`text-sm font-mono text-center font-bold ${step.color}`}>{step.detail}</span>
                </motion.div>

                {idx < steps.length - 1 && (
                  <div className="text-panel-border rotate-90 md:rotate-0 my-2 md:my-0">
                    <Link2 size={20} />
                  </div>
                )}
              </React.Fragment>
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
