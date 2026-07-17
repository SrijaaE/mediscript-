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
        return 'bg-safe-glow text-safe border-safe/30';
      case BadgeVariant.REVIEW:
        return 'bg-review-glow text-review border-review/30';
      case BadgeVariant.CRITICAL:
        return 'bg-critical-glow text-critical border-critical/30';
      case BadgeVariant.INFO:
      default:
        return 'bg-info-glow text-info border-info/30';
    }
  };

  return (
    <span className={cn(
      "inline-flex items-center px-2.5 py-1 border rounded-full text-xs font-semibold uppercase tracking-wider",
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
