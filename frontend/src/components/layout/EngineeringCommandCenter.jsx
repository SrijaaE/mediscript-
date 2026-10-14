import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Activity, ShieldCheck, Database, Zap, Clock, Terminal } from 'lucide-react';
import GlassCard from '../shared/GlassCard';
import StatusBadge, { BadgeVariant } from '../shared/StatusBadge';
import SectionHeader from '../shared/SectionHeader';

// Reusable SVG Radial Gauge
const RadialGauge = ({ value, color, label }) => {
  const radius = 35;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - value * circumference;
  
  return (
    <div className="flex flex-col items-center gap-2">
      <div className="relative w-[80px] h-[80px]">
        {/* Background Circle */}
        <svg width="80" height="80" viewBox="0 0 80 80">
          <circle 
            cx="40" cy="40" r={radius} 
            fill="transparent" 
            stroke="var(--panel-border)" 
            strokeWidth="6" 
          />
          {/* Animated Value Circle */}
          <motion.circle 
            cx="40" cy="40" r={radius} 
            fill="transparent" 
            stroke={color} 
            strokeWidth="6"
            strokeLinecap="round"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset }}
            transition={{ duration: 1.5, ease: "easeOut" }}
            className="-rotate-90 origin-center"
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="font-mono text-sm font-bold">{(value * 100).toFixed(0)}%</span>
        </div>
      </div>
      <span className="text-xs text-muted uppercase font-semibold text-center max-w-[80px]">{label}</span>
    </div>
  );
};

export default function EngineeringCommandCenter() {
  const [pipelineData, setPipelineData] = useState({
    oqi: {
      overall: 0.92,
      band: "EXCELLENT",
      ocr: 0.89,
      recoverability: 0.98,
      bbox: 0.95,
      completeness: 0.91
    },
    latency: {
      opencv: 31,
      ocr: 143,
      recoverability: 18,
      kb: 9,
      validation: 5
    }
  });

  return (
    <div className="p-6 flex-1 flex flex-col gap-6 max-w-7xl mx-auto w-full">
      
      <div className="flex justify-between items-end">
        <div>
          <h2 className="text-2xl font-bold mb-1">Engineering Command Center</h2>
          <p className="text-muted text-sm">System state, OQI metrics, and latency diagnostics.</p>
        </div>
        <StatusBadge variant={BadgeVariant.SAFE}>
          <Terminal size={14} className="mr-1 inline" /> SYSTEMS NOMINAL
        </StatusBadge>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-[1fr_3fr] gap-6">
        
        {/* LEFT COLUMN: System Health & OQI */}
        <div className="flex flex-col gap-6">
          
          <GlassCard className="p-6">
            <SectionHeader icon={<Activity size={16} />} title="System Health" />
            <div className="flex flex-col gap-4">
              <div className="flex justify-between items-center">
                <span className="text-sm flex items-center gap-2 text-muted">
                  <Database size={14} className="text-info" /> Knowledge Base
                </span>
                <StatusBadge variant={BadgeVariant.SAFE}>1000+ ENTITIES</StatusBadge>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm flex items-center gap-2 text-muted">
                  <Zap size={14} className="text-primary" /> OCR Pipeline
                </span>
                <StatusBadge variant={BadgeVariant.SAFE}>READY</StatusBadge>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm flex items-center gap-2 text-muted">
                  <ShieldCheck size={14} className="text-safe" /> Clinical Rules
                </span>
                <StatusBadge variant={BadgeVariant.SAFE}>ACTIVE</StatusBadge>
              </div>
            </div>
          </GlassCard>

          <GlassCard className="p-6">
            <div className="flex justify-between items-center mb-4">
              <SectionHeader title="OQI Tracker" noMargin />
              <StatusBadge variant={pipelineData.oqi.band === 'EXCELLENT' ? BadgeVariant.SAFE : BadgeVariant.REVIEW}>
                {pipelineData.oqi.band}
              </StatusBadge>
            </div>
            
            <div className="grid grid-cols-2 gap-6 mt-6">
              <RadialGauge value={pipelineData.oqi.ocr} color="var(--primary)" label="OCR Conf" />
              <RadialGauge value={pipelineData.oqi.recoverability} color="var(--safe)" label="Recovery" />
              <RadialGauge value={pipelineData.oqi.bbox} color="var(--info)" label="BBox Quality" />
              <RadialGauge value={pipelineData.oqi.completeness} color="var(--review)" label="Density" />
            </div>
          </GlassCard>
          
        </div>

        {/* RIGHT COLUMN: Pipeline Waterfall */}
        <GlassCard className="p-6 flex flex-col">
          <SectionHeader icon={<Clock size={16} />} title="Pipeline Execution Trace" />
          
          <div className="flex-1 flex flex-col gap-3 relative">
            {/* Waterfall Items */}
            {[
              { name: 'Vision Preprocessing', module: 'OpenCV CLAHE', latency: pipelineData.latency.opencv, color: 'bg-primary', pct: 15 },
              { name: 'Text Extraction', module: 'PaddleOCR DB++ & SVTR', latency: pipelineData.latency.ocr, color: 'bg-info', pct: 65 },
              { name: 'Spatial Structuring', module: 'Recoverability Engine', latency: pipelineData.latency.recoverability, color: 'bg-review', pct: 8 },
              { name: 'Fuzzy Validation', module: 'RapidFuzz WRatio', latency: pipelineData.latency.kb, color: 'bg-safe', pct: 5 },
              { name: 'Clinical Intelligence', module: 'Decision & Alert Engines', latency: pipelineData.latency.validation, color: 'bg-critical', pct: 2 },
            ].map((stage, idx) => (
              <motion.div 
                key={stage.name}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: idx * 0.15 }}
                className="flex items-center gap-4 p-4 bg-slate-50 border border-slate-200 rounded-md"
              >
                <div className="flex-1">
                  <div className="flex justify-between mb-2">
                    <span className="font-semibold text-sm text-slate-900">{stage.name}</span>
                    <span className="font-mono text-sm text-muted">{stage.module}</span>
                  </div>
                  {/* Waterfall Bar */}
                  <div className="w-full h-1.5 bg-slate-200 rounded-full overflow-hidden">
                    <motion.div 
                      initial={{ width: 0 }} 
                      animate={{ width: `${stage.pct}%` }} 
                      transition={{ duration: 0.8, delay: 0.5 + (idx * 0.1) }}
                      className={`h-full ${stage.color}`}
                    />
                  </div>
                </div>
                <div className="w-16 text-right">
                  <span className="font-mono font-bold text-main">{stage.latency}ms</span>
                </div>
              </motion.div>
            ))}
          </div>

        </GlassCard>

      </div>
    </div>
  );
}
