import React from 'react';
import PropTypes from 'prop-types';
import { Activity } from 'lucide-react';
import GlassCard from './GlassCard';

export function EmptyState({ icon: Icon, title, description, className }) {
  return (
    <GlassCard className={`p-8 flex flex-col items-center justify-center text-center gap-3 min-h-[200px] ${className || ''}`}>
      {Icon && <Icon size={32} className="text-muted opacity-50" />}
      <div>
        <h4 className="text-sm font-semibold text-main">{title}</h4>
        <p className="text-xs text-muted mt-1 max-w-sm">{description}</p>
      </div>
    </GlassCard>
  );
}

EmptyState.propTypes = {
  icon: PropTypes.elementType,
  title: PropTypes.string.isRequired,
  description: PropTypes.string,
  className: PropTypes.string,
};

export function LoadingState({ message = "Processing...", className }) {
  return (
    <GlassCard className={`p-8 flex flex-col items-center justify-center gap-3 min-h-[200px] ${className || ''}`}>
      <Activity size={28} className="text-primary animate-spin" />
      <span className="text-sm font-medium text-muted">{message}</span>
    </GlassCard>
  );
}

LoadingState.propTypes = {
  message: PropTypes.string,
  className: PropTypes.string,
};
