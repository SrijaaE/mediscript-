import React from 'react';
import PropTypes from 'prop-types';
import GlassCard from './GlassCard';
import { cn } from './GlassCard';

export default function MetricCard({ title, value, unit, icon: Icon, className }) {
  return (
    <GlassCard className={cn("p-4 flex flex-col gap-2", className)}>
      <div className="flex justify-between items-center text-muted">
        <h3 className="text-sm font-medium">{title}</h3>
        {Icon && <Icon size={16} />}
      </div>
      <div className="flex items-baseline gap-1">
        <span className="text-2xl font-bold text-main">{value}</span>
        {unit && <span className="text-sm text-muted font-mono">{unit}</span>}
      </div>
    </GlassCard>
  );
}

MetricCard.propTypes = {
  title: PropTypes.string.isRequired,
  value: PropTypes.oneOfType([PropTypes.string, PropTypes.number]).isRequired,
  unit: PropTypes.string,
  icon: PropTypes.elementType,
  className: PropTypes.string,
};
