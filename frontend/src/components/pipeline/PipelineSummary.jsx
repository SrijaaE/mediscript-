import React from 'react';
import PropTypes from 'prop-types';
import { Clock, Activity, ShieldAlert, Cpu } from 'lucide-react';
import GlassCard from '../shared/GlassCard';
import MetricCard from '../shared/MetricCard';
import SectionHeader from '../shared/SectionHeader';

export default function PipelineSummary({ metrics, isProcessing }) {
  if (!metrics && !isProcessing) return null;

  const latency = metrics?.latency || 0;
  const regions = metrics?.ocrRegions || 0;
  const avgConf = metrics?.avgConfidence ? (metrics.avgConfidence * 100).toFixed(1) : 0;
  const reviewCount = metrics?.needsReview || 0;

  return (
    <div className="mb-6 flex flex-col">
      <SectionHeader title="Pipeline Summary" description="Real-time execution metrics" />
      
      <GlassCard className="p-4 bg-black/20">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <MetricCard 
            title="Processing Time" 
            value={isProcessing ? '---' : latency} 
            unit={isProcessing ? '' : 'ms'} 
            icon={Clock} 
            className="border-primary/20 bg-panel-bg shadow-none"
          />
          <MetricCard 
            title="OQI (Quality)" 
            value={isProcessing ? '---' : `${avgConf}%`}
            icon={Activity} 
            className={`shadow-none ${!isProcessing && avgConf >= 85 ? 'border-safe/20 text-safe' : 'border-review/20 text-review'}`}
          />
          <MetricCard 
            title="Entities Found" 
            value={isProcessing ? '---' : regions} 
            icon={Cpu} 
            className="border-info/20 bg-panel-bg shadow-none text-info"
          />
          <MetricCard 
            title="Review Flags" 
            value={isProcessing ? '---' : reviewCount} 
            icon={ShieldAlert} 
            className={`shadow-none ${!isProcessing && reviewCount > 0 ? 'border-review/20 text-review bg-review-glow' : 'border-safe/20 text-safe bg-safe-glow'}`}
          />
        </div>
      </GlassCard>
    </div>
  );
}

PipelineSummary.propTypes = {
  metrics: PropTypes.shape({
    latency: PropTypes.number,
    ocrRegions: PropTypes.number,
    avgConfidence: PropTypes.number,
    needsReview: PropTypes.number,
  }),
  isProcessing: PropTypes.bool
};
