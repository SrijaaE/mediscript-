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
        "bg-panel-bg border border-panel-border rounded-md shadow-[0_4px_6px_-1px_rgba(0,0,0,0.2)]",
        hover && "transition-colors duration-200 hover:border-muted/30",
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
