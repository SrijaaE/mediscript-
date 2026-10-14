import React from 'react';
import { motion } from 'framer-motion';
import StatusBadge, { BadgeVariant } from '../shared/StatusBadge';

export default function PipelineNode({ title, module, status, latency, isActive, onClick }) {
  return (
    <motion.div 
      whileHover={{ scale: 1.02 }}
      onClick={onClick}
      className={`
        cursor-pointer p-4 rounded-lg border flex justify-between items-center transition-all duration-200
        ${isActive ? 'bg-teal-50 border-teal-700 shadow-sm ring-1 ring-teal-700' : 'bg-white border-slate-200 hover:border-slate-300 shadow-card'}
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
