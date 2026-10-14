import React from 'react';
import PropTypes from 'prop-types';
import { cn } from './GlassCard';

export default function SectionHeader({ title, description, badge, action, className }) {
  return (
    <div className={cn("flex items-center justify-between border-b border-[var(--panel-border)] pb-3 mb-3", className)}>
      <div>
        <div className="flex items-center gap-2">
          <h2 className="text-sm font-bold text-slate-800 tracking-tight uppercase tracking-wider">{title}</h2>
          {badge}
        </div>
        {description && <p className="text-xs text-slate-500 mt-0.5">{description}</p>}
      </div>
      {action && <div>{action}</div>}
    </div>
  );
}

SectionHeader.propTypes = {
  title: PropTypes.string.isRequired,
  description: PropTypes.string,
  badge: PropTypes.node,
  action: PropTypes.node,
  className: PropTypes.string,
};
