import React from 'react';
import { motion } from 'framer-motion';
import StatusBadge, { BadgeVariant } from '../shared/StatusBadge';

export default function PipelineNode({ title, module, status, latency, isActive, onClick }) {
  return (
    <motion.div 
      whileHover={{ scale: 1.02 }}
      onClick={onClick}
      className={`
        cursor-pointer p-4 rounded-lg border flex justify-between items-center transition-all duration-300
        ${isActive ? 'bg-white/10 border-primary shadow-[0_0_15px_var(--primary-glow)]' : 'bg-panel-bg border-panel-border'}
      `}
    >
      <div>
        <h4 className={`font-semibold text-sm ${isActive ? 'text-primary' : 'text-main'}`}>{title}</h4>
        <span className="font-mono text-xs text-muted">{module}</span>
      </div>
      <div className="flex flex-col items-end gap-2">
        <StatusBadge variant={status === 'SUCCESS' ? BadgeVariant.SAFE : BadgeVariant.REVIEW}>
          {status}
        </StatusBadge>
        <span className="font-mono text-xs font-bold text-main">{latency}ms</span>
      </div>
    </motion.div>
  );
}
