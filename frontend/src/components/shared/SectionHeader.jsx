import React from 'react';
import PropTypes from 'prop-types';
import { cn } from './GlassCard';

export default function SectionHeader({ title, description, className }) {
  return (
    <div className={cn("flex flex-col gap-1 border-b border-panel-border pb-4 mb-4", className)}>
      <h2 className="text-lg font-bold text-main">{title}</h2>
      {description && <p className="text-sm text-muted">{description}</p>}
    </div>
  );
}

SectionHeader.propTypes = {
  title: PropTypes.string.isRequired,
  description: PropTypes.string,
  className: PropTypes.string,
};
