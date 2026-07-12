import React from 'react';
import { CheckCircle2, Circle, Loader2 } from 'lucide-react';

export default function InteractiveTimeline({ activeStage }) {
  const stages = [
    { id: 'CV', label: 'OpenCV Normalization' },
    { id: 'OCR', label: 'PaddleOCR Extraction' },
    { id: 'NLP', label: 'Medical Intelligence' },
    { id: 'DONE', label: 'Clinical Validation' }
  ];

  const getStageStatus = (stageId, currentStage) => {
    const stageIndex = stages.findIndex(s => s.id === stageId);
    const currentIndex = stages.findIndex(s => s.id === currentStage);
    
    if (currentStage === '') return 'pending';
    if (currentIndex > stageIndex || currentStage === 'DONE') return 'completed';
    if (currentIndex === stageIndex) return 'active';
    return 'pending';
  };

  return (
    <div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '1.5rem' }}>
      <h3 className="font-semibold text-sm text-muted uppercase tracking-wider mb-4">Pipeline Execution</h3>
      
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', position: 'relative' }}>
        {/* Connecting Line */}
        <div style={{ position: 'absolute', top: '12px', left: '10%', right: '10%', height: '2px', background: 'var(--panel-border)', zIndex: 0 }} />
        
        {stages.map((stage) => {
          const status = getStageStatus(stage.id, activeStage);
          
          let icon;
          let colorClass;
          
          if (status === 'completed') {
            icon = <CheckCircle2 size={24} />;
            colorClass = 'text-safe';
          } else if (status === 'active') {
            icon = <Loader2 size={24} className="animate-spin" />;
            colorClass = 'text-primary';
          } else {
            icon = <Circle size={24} />;
            colorClass = 'text-muted';
          }
          
          return (
            <div key={stage.id} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.5rem', zIndex: 1, background: 'var(--panel-bg)', padding: '0 0.5rem' }}>
              <div className={colorClass}>
                {icon}
              </div>
              <span className={`text-xs font-semibold ${status === 'active' ? 'text-primary' : 'text-muted'}`}>
                {stage.label}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
