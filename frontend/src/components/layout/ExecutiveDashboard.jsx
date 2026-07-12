import React from 'react';
import { motion } from 'framer-motion';
import { Activity, Clock, ShieldAlert, Cpu } from 'lucide-react';

export default function ExecutiveDashboard({ metrics }) {
  if (!metrics) return null;

  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
      
      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="glass-panel" style={{ padding: '1rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
        <div style={{ background: 'var(--primary-glow)', padding: '0.75rem', borderRadius: 'var(--radius-md)' }}>
          <Clock size={24} className="text-primary" />
        </div>
        <div>
          <p className="text-muted text-xs font-semibold uppercase tracking-wide">Pipeline Latency</p>
          <p className="text-2xl font-bold">{metrics.latency || '90'} <span className="text-sm font-normal text-muted">ms</span></p>
        </div>
      </motion.div>

      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="glass-panel" style={{ padding: '1rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
        <div style={{ background: 'rgba(14, 165, 233, 0.15)', padding: '0.75rem', borderRadius: 'var(--radius-md)' }}>
          <Cpu size={24} className="text-info" />
        </div>
        <div>
          <p className="text-muted text-xs font-semibold uppercase tracking-wide">OCR Regions</p>
          <p className="text-2xl font-bold">{metrics.ocrRegions || 0}</p>
        </div>
      </motion.div>

      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="glass-panel" style={{ padding: '1rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
        <div style={{ background: 'rgba(16, 185, 129, 0.15)', padding: '0.75rem', borderRadius: 'var(--radius-md)' }}>
          <Activity size={24} className="text-safe" />
        </div>
        <div>
          <p className="text-muted text-xs font-semibold uppercase tracking-wide">Avg Confidence</p>
          <p className="text-2xl font-bold">{metrics.avgConfidence ? (metrics.avgConfidence * 100).toFixed(1) : 0}%</p>
        </div>
      </motion.div>

      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }} className="glass-panel" style={{ padding: '1rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
        <div style={{ background: metrics.needsReview > 0 ? 'var(--review-glow)' : 'var(--safe-glow)', padding: '0.75rem', borderRadius: 'var(--radius-md)' }}>
          <ShieldAlert size={24} className={metrics.needsReview > 0 ? 'text-review' : 'text-safe'} />
        </div>
        <div>
          <p className="text-muted text-xs font-semibold uppercase tracking-wide">Review Flags</p>
          <p className="text-2xl font-bold">{metrics.needsReview || 0}</p>
        </div>
      </motion.div>
      
    </div>
  );
}
