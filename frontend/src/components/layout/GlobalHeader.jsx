import React from 'react';
import PropTypes from 'prop-types';
import { Link, useLocation } from 'react-router-dom';
import { Activity, ShieldCheck } from 'lucide-react';
import { AppState } from '../../constants/AppStates';
import StatusBadge, { BadgeVariant } from '../shared/StatusBadge';

export default function GlobalHeader({ onNavigateHome }) {
  const location = useLocation();

  return (
    <header className="flex justify-between items-center px-6 py-4 border-b border-panel-border bg-background z-50">
      <Link 
        to="/" 
        className="flex items-center gap-3 no-underline text-inherit" 
        onClick={onNavigateHome}
      >
        <Activity className="text-primary" size={24} />
        <h1 className="text-xl font-extrabold tracking-tight">MediScript Platform</h1>
      </Link>
      
      <div className="flex items-center gap-6">
        <nav className="flex gap-4 mr-4">
          <Link 
            to="/command-center" 
            className={`text-sm font-semibold no-underline ${location.pathname === '/command-center' ? 'text-primary' : 'text-muted hover:text-main'}`}
          >
            Command Center
          </Link>
          <Link 
            to="/architecture" 
            className={`text-sm font-semibold no-underline ${location.pathname === '/architecture' ? 'text-primary' : 'text-muted hover:text-main'}`}
          >
            Architecture
          </Link>
          <Link 
            to="/benchmarks" 
            className={`text-sm font-semibold no-underline ${location.pathname === '/benchmarks' ? 'text-primary' : 'text-muted hover:text-main'}`}
          >
            Benchmarks
          </Link>
        </nav>

        <StatusBadge variant={BadgeVariant.INFO} className="flex items-center gap-1">
          <ShieldCheck size={14} /> 
          <span>Clinical Guardrails Active</span>
        </StatusBadge>
      </div>
    </header>
  );
}

GlobalHeader.propTypes = {
  onNavigateHome: PropTypes.func.isRequired,
};
