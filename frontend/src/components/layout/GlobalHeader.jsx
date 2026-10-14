import React from 'react';
import PropTypes from 'prop-types';
import { Link, useLocation } from 'react-router-dom';
import { FileText, ShieldCheck, CheckCircle2 } from 'lucide-react';
import StatusBadge, { BadgeVariant } from '../shared/StatusBadge';

export default function GlobalHeader({ onNavigateHome, activeDocumentName }) {
  const location = useLocation();

  return (
    <header className="flex justify-between items-center px-6 py-3 border-b border-[var(--panel-border)] bg-white sticky top-0 z-50 shadow-sm">
      <div className="flex items-center gap-6">
        <Link 
          to="/" 
          className="flex items-center gap-2.5 no-underline text-inherit group" 
          onClick={onNavigateHome}
        >
          <div className="w-8 h-8 rounded bg-[var(--primary-subtle)] border border-[var(--primary-border)] flex items-center justify-center text-[var(--primary)] group-hover:bg-[var(--primary)] group-hover:text-white transition-colors">
            <FileText size={18} strokeWidth={2.2} />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-base font-bold tracking-tight text-slate-900 leading-none">MediScript AI</span>
              <span className="text-[0.65rem] font-bold px-1.5 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200 tracking-wider">WORKSTATION</span>
            </div>
            <p className="text-[0.6875rem] text-slate-500 font-medium">Clinical Document Intelligence & Verification</p>
          </div>
        </Link>

        {activeDocumentName && (
          <div className="hidden md:flex items-center gap-2 pl-4 border-l border-slate-200 text-xs">
            <span className="text-slate-400 font-medium">Active Record:</span>
            <span className="font-mono font-semibold text-slate-700 bg-slate-50 px-2 py-0.5 rounded border border-slate-200">
              {activeDocumentName}
            </span>
          </div>
        )}
      </div>
      
      <div className="flex items-center gap-5">
        <nav className="flex items-center gap-1">
          <Link 
            to="/" 
            className={`px-3 py-1.5 text-xs font-semibold rounded transition-colors no-underline ${
              location.pathname === '/' 
                ? 'bg-slate-100 text-[var(--primary)] font-bold' 
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
            }`}
          >
            Review Workspace
          </Link>
          <Link 
            to="/command-center" 
            className={`px-3 py-1.5 text-xs font-semibold rounded transition-colors no-underline ${
              location.pathname === '/command-center' 
                ? 'bg-slate-100 text-[var(--primary)] font-bold' 
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
            }`}
          >
            Telemetry
          </Link>
          <Link 
            to="/architecture" 
            className={`px-3 py-1.5 text-xs font-semibold rounded transition-colors no-underline ${
              location.pathname === '/architecture' 
                ? 'bg-slate-100 text-[var(--primary)] font-bold' 
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
            }`}
          >
            Architecture
          </Link>
          <Link 
            to="/benchmarks" 
            className={`px-3 py-1.5 text-xs font-semibold rounded transition-colors no-underline ${
              location.pathname === '/benchmarks' 
                ? 'bg-slate-100 text-[var(--primary)] font-bold' 
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
            }`}
          >
            Formulary Benchmarks
          </Link>
        </nav>

        <div className="hidden sm:flex items-center pl-4 border-l border-slate-200">
          <StatusBadge variant={BadgeVariant.SAFE} className="flex items-center gap-1.5 font-medium">
            <span className="w-1.5 h-1.5 rounded-full bg-[var(--safe)] animate-pulse" />
            <span>Deterministic Guardrails Active</span>
          </StatusBadge>
        </div>
      </div>
    </header>
  );
}

GlobalHeader.propTypes = {
  onNavigateHome: PropTypes.func.isRequired,
  activeDocumentName: PropTypes.string,
};
