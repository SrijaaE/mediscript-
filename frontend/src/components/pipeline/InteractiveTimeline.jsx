import React, { useEffect, useState } from 'react';
import PropTypes from 'prop-types';
import { motion } from 'framer-motion';
import { CheckCircle2, Loader2, Database, BrainCircuit, Activity, ShieldAlert, Cpu, FileText, Fingerprint } from 'lucide-react';
import GlassCard from '../shared/GlassCard';
import SectionHeader from '../shared/SectionHeader';
import StatusBadge, { BadgeVariant } from '../shared/StatusBadge';

// The 11-Step Hero Pipeline
const PIPELINE_STAGES = [
  { id: 'cv_enhance', label: 'OpenCV Enhancement', icon: Activity, avgTime: '34 ms' },
  { id: 'ocr_detect', label: 'PP-OCR Detection', icon: Fingerprint, avgTime: '109 ms' },
  { id: 'ocr_recog', label: 'PP-OCR Recognition', icon: Fingerprint, avgTime: '182 ms' },
  { id: 'pbb', label: 'Prescription Block Builder', icon: Database, avgTime: '18 ms' },
  { id: 'normalize', label: 'Normalization', icon: Cpu, avgTime: '4 ms' },
  { id: 'entity', label: 'Entity Extraction', icon: Cpu, avgTime: '7 ms' },
  { id: 'kb_search', label: 'Knowledge Base Search', icon: Database, avgTime: '12 ms' },
  { id: 'fuzz', label: 'RapidFuzz Candidate Ranking', icon: BrainCircuit, avgTime: '9 ms' },
  { id: 'safety', label: 'Clinical Validation', icon: ShieldAlert, avgTime: '5 ms' },
  { id: 'fusion', label: 'Confidence Fusion', icon: Activity, avgTime: '2 ms' },
  { id: 'digital', label: 'Digital Prescription', icon: FileText, avgTime: '1 ms' },
];

export default function InteractiveTimeline({ isProcessing, onComplete }) {
  const [activeStageIdx, setActiveStageIdx] = useState(0);

  useEffect(() => {
    if (!isProcessing) {
      setActiveStageIdx(0);
      return;
    }

    let currentIdx = 0;
    const executeStage = () => {
      if (currentIdx >= PIPELINE_STAGES.length) {
        if (onComplete) onComplete();
        return;
      }
      
      setActiveStageIdx(currentIdx);
      
      const stageTimeMs = parseInt(PIPELINE_STAGES[currentIdx].avgTime.replace(' ms', ''));
      const visualDelay = Math.max(stageTimeMs * 4, 150); 
      
      currentIdx++;
      setTimeout(executeStage, visualDelay);
    };

    executeStage();

  }, [isProcessing]);

  const getOverallStatus = () => {
    if (!isProcessing && activeStageIdx === 0) return { label: 'Queued', variant: BadgeVariant.INFO };
    if (activeStageIdx >= PIPELINE_STAGES.length) return { label: 'Completed', variant: BadgeVariant.SAFE };
    return { label: 'Running', variant: BadgeVariant.REVIEW };
  };
  const status = getOverallStatus();

  return (
    <div className="mb-6 flex flex-col">
      
      <div className="flex justify-between items-end mb-4 border-b border-panel-border pb-2">
        <div>
          <h3 className="font-bold text-lg text-main flex items-center gap-2">
            <Cpu size={20} className="text-primary" /> Pipeline Execution
          </h3>
          <p className="text-xs text-muted">Deterministic processing sequence</p>
        </div>
        <StatusBadge variant={status.variant} className="mb-1">
          {status.label}
        </StatusBadge>
      </div>
      
      <GlassCard className="p-6">
        <div className="relative grid grid-cols-[repeat(11,minmax(0,1fr))] gap-2">
          
          {/* Progress Line */}
          <div className="absolute top-6 left-[4%] right-[4%] h-0.5 bg-panel-border z-0" />
          
          <motion.div 
            className="absolute top-6 left-[4%] h-0.5 bg-primary z-10"
            initial={{ width: '0%' }}
            animate={{ width: `${(Math.min(activeStageIdx, PIPELINE_STAGES.length - 1) / (PIPELINE_STAGES.length - 1)) * 92}%` }}
            transition={{ duration: 0.3 }}
          />

          {PIPELINE_STAGES.map((stage, idx) => {
            const isPast = idx < activeStageIdx;
            const isCurrent = idx === activeStageIdx && isProcessing;
            const Icon = stage.icon;
            
            let stateColor = 'border-panel-border';
            let iconColor = 'text-muted';
            if (isPast) {
              stateColor = 'border-safe';
              iconColor = 'text-safe';
            } else if (isCurrent) {
              stateColor = 'border-primary';
              iconColor = 'text-primary';
            }

            return (
              <div key={stage.id} className="flex flex-col items-center z-20">
                
                {/* Node Circle */}
                <motion.div 
                  className={`w-12 h-12 rounded-full bg-panel-bg border-2 ${stateColor} flex items-center justify-center mb-3 ${isCurrent ? 'shadow-[0_0_15px_rgba(37,99,235,0.4)]' : ''}`}
                  animate={{ scale: isCurrent ? 1.1 : 1 }}
                >
                  {isPast ? (
                    <CheckCircle2 size={20} className="text-safe" />
                  ) : isCurrent ? (
                    <Loader2 size={20} className="text-primary animate-spin" />
                  ) : (
                    <Icon size={18} className={iconColor} />
                  )}
                </motion.div>

                {/* Label & Timing */}
                <div className="text-center">
                  <p className={`font-semibold text-[0.65rem] leading-tight max-w-[70px] mx-auto mb-1 ${(isPast || isCurrent) ? 'text-main' : 'text-muted'}`}>
                    {stage.label}
                  </p>
                  
                  {/* Granular Timing Profile */}
                  <div 
                    className={`inline-block px-1.5 py-0.5 text-[0.6rem] font-mono rounded border ${isPast ? 'bg-safe-glow text-safe border-safe' : 'bg-transparent text-muted border-transparent'} ${(isPast || isCurrent) ? 'opacity-100' : 'opacity-40'}`}
                  >
                    {stage.avgTime}
                  </div>
                </div>

              </div>
            );
          })}
        </div>
      </GlassCard>
    </div>
  );
}

InteractiveTimeline.propTypes = {
  isProcessing: PropTypes.bool.isRequired,
  onComplete: PropTypes.func
};
