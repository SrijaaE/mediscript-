import React from 'react';
import PropTypes from 'prop-types';
import { cn } from './GlassCard';

export const BadgeVariant = Object.freeze({
  SAFE: 'safe',
  REVIEW: 'review',
  CRITICAL: 'critical',
  INFO: 'info'
});

export default function StatusBadge({ variant = BadgeVariant.INFO, children, className }) {
  
  const getVariantStyles = (v) => {
    switch (v) {
      case BadgeVariant.SAFE:
        return 'bg-[var(--safe-bg)] text-[var(--safe)] border-[var(--safe-border)]';
      case BadgeVariant.REVIEW:
        return 'bg-[var(--review-bg)] text-[var(--review)] border-[var(--review-border)]';
      case BadgeVariant.CRITICAL:
        return 'bg-[var(--critical-bg)] text-[var(--critical)] border-[var(--critical-border)]';
      case BadgeVariant.INFO:
      default:
        return 'bg-[var(--info-bg)] text-[var(--info)] border-[var(--info-border)]';
    }
  };

  return (
    <span className={cn(
      "inline-flex items-center px-2 py-0.5 border rounded text-[0.7rem] font-semibold tracking-wide",
      getVariantStyles(variant),
      className
    )}>
      {children}
    </span>
  );
}

StatusBadge.propTypes = {
  variant: PropTypes.oneOf(Object.values(BadgeVariant)),
  children: PropTypes.node.isRequired,
  className: PropTypes.string,
};
