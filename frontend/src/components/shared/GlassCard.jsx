import React from 'react';
import PropTypes from 'prop-types';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs) {
  return twMerge(clsx(inputs));
}

export default function GlassCard({ children, className, hover = false, ...props }) {
  return (
    <div 
      className={cn(
        "bg-white border border-[var(--panel-border)] rounded-md shadow-[var(--shadow-card)]",
        hover && "transition-all duration-150 hover:border-slate-300 hover:shadow-[var(--shadow-hover)]",
        className
      )}
      {...props}
    >
      {children}
    </div>
  );
}

GlassCard.propTypes = {
  children: PropTypes.node.isRequired,
  className: PropTypes.string,
  hover: PropTypes.bool,
};
