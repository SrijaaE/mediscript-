import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { CheckCircle2, Clock, Loader2, Database, BrainCircuit, Activity, ShieldAlert, Cpu, FileText, Fingerprint } from 'lucide-react';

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

    // Simulate the ultra-fast pipeline timings exactly as a real system would process it
    let currentIdx = 0;
    const executeStage = () => {
      if (currentIdx >= PIPELINE_STAGES.length) {
        if (onComplete) onComplete();
        return;
      }
      
      setActiveStageIdx(currentIdx);
      
      // Extract the ms from the avgTime string for the delay
      const stageTimeMs = parseInt(PIPELINE_STAGES[currentIdx].avgTime.replace(' ms', ''));
      // Scale it up slightly so the user can actually see it happen (e.g. 5x slower for demo purposes)
      // but if it's less than 50ms, give it at least a baseline so it doesn't just flash instantly
      const visualDelay = Math.max(stageTimeMs * 4, 150); 
      
      currentIdx++;
      setTimeout(executeStage, visualDelay);
    };

    // Start the chain
    executeStage();

  }, [isProcessing]);

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '2rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
        <h3 className="font-semibold text-sm uppercase tracking-wider text-muted flex items-center gap-2">
          <Cpu size={16} /> Pipeline Execution
        </h3>
        {activeStageIdx >= PIPELINE_STAGES.length && (
          <span className="badge badge-safe">Pipeline Complete</span>
        )}
      </div>
      
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(11, 1fr)', gap: '0.5rem', position: 'relative' }}>
        
        {/* Progress Line */}
        <div style={{ position: 'absolute', top: '24px', left: '4%', right: '4%', height: '2px', background: 'var(--panel-border)', zIndex: 0 }} />
        
        <motion.div 
          style={{ position: 'absolute', top: '24px', left: '4%', height: '2px', background: 'var(--primary)', zIndex: 1 }}
          initial={{ width: '0%' }}
          animate={{ width: `${(Math.min(activeStageIdx, PIPELINE_STAGES.length - 1) / (PIPELINE_STAGES.length - 1)) * 92}%` }}
          transition={{ duration: 0.3 }}
        />

        {PIPELINE_STAGES.map((stage, idx) => {
          const isPast = idx < activeStageIdx;
          const isCurrent = idx === activeStageIdx && isProcessing;
          const Icon = stage.icon;
          
          let stateColor = 'var(--panel-border)';
          let iconColor = 'var(--text-muted)';
          if (isPast) {
            stateColor = 'var(--safe)';
            iconColor = 'var(--safe)';
          } else if (isCurrent) {
            stateColor = 'var(--primary)';
            iconColor = 'var(--primary)';
          }

          return (
            <div key={stage.id} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', zIndex: 2 }}>
              
              {/* Node Circle */}
              <motion.div 
                style={{ 
                  width: '48px', height: '48px', borderRadius: '50%', 
                  background: 'var(--bg-color)', border: `2px solid ${stateColor}`,
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  boxShadow: isCurrent ? '0 0 15px rgba(59, 130, 246, 0.4)' : 'none',
                  marginBottom: '0.75rem'
                }}
                animate={{ scale: isCurrent ? 1.1 : 1 }}
              >
                {isPast ? (
                  <CheckCircle2 size={20} color="var(--safe)" />
                ) : isCurrent ? (
                  <Loader2 size={20} color="var(--primary)" className="animate-spin" />
                ) : (
                  <Icon size={18} color={iconColor} />
                )}
              </motion.div>

              {/* Label & Timing */}
              <div style={{ textAlign: 'center' }}>
                <p className="font-semibold" style={{ fontSize: '0.7rem', color: isPast || isCurrent ? 'var(--text-main)' : 'var(--text-muted)', lineHeight: 1.2, maxWidth: '80px', margin: '0 auto 4px auto' }}>
                  {stage.label}
                </p>
                
                {/* Granular Timing Profile */}
                <div 
                  className="badge font-mono" 
                  style={{ 
                    padding: '2px 6px', fontSize: '0.65rem', 
                    background: isPast ? 'var(--safe-glow)' : 'transparent',
                    color: isPast ? 'var(--safe)' : 'var(--text-muted)',
                    border: `1px solid ${isPast ? 'var(--safe)' : 'transparent'}`,
                    opacity: isPast || isCurrent ? 1 : 0.4
                  }}
                >
                  {stage.avgTime}
                </div>
              </div>

            </div>
          );
        })}
      </div>
    </div>
  );
}
