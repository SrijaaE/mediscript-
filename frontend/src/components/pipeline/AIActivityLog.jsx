import React, { useEffect, useRef } from 'react';
import PropTypes from 'prop-types';
import { motion, AnimatePresence } from 'framer-motion';
import { ShieldCheck, AlertTriangle, AlertCircle, Info, FileText } from 'lucide-react';
import GlassCard from '../shared/GlassCard';
import SectionHeader from '../shared/SectionHeader';

export default function AIActivityLog({ logs }) {
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  const getLogStyle = (level) => {
    switch(level) {
      case 'SUCCESS': return { color: 'text-safe', bg: 'bg-safe/5', border: 'border-safe/20', icon: ShieldCheck };
      case 'WARNING': return { color: 'text-review', bg: 'bg-review/5', border: 'border-review/20', icon: AlertTriangle };
      case 'CRITICAL': return { color: 'text-critical', bg: 'bg-critical/5', border: 'border-critical/20', icon: AlertCircle };
      case 'INFO': 
      default: return { color: 'text-info', bg: 'bg-info/5', border: 'border-info/20', icon: Info };
    }
  };

  return (
    <div className="flex flex-col h-[350px]">
      <SectionHeader title="Clinical System Audit Log" description="Real-time execution trace of the deterministic backend pipeline." />
      
      <GlassCard className="flex-1 flex flex-col overflow-hidden bg-black/40">
        <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-3">
          <AnimatePresence initial={false}>
            {logs.map((log, i) => {
              const style = getLogStyle(log.level);
              const Icon = style.icon;
              
              return (
                <motion.div 
                  key={i}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.2 }}
                  className={`flex gap-3 p-3 rounded-md border ${style.border} ${style.bg}`}
                >
                  <div className={`mt-0.5 ${style.color}`}>
                    <Icon size={16} />
                  </div>
                  <div className="flex-1">
                    <div className="flex justify-between items-center mb-1">
                      <span className={`text-xs font-bold tracking-wider ${style.color}`}>{log.level}</span>
                      <span className="text-xs text-muted font-mono">{log.time}</span>
                    </div>
                    <p className="text-sm text-main font-medium">{log.message}</p>
                    
                    {log.evidence && (
                      <div className="mt-2 text-xs text-muted font-mono border-t border-panel-border pt-2 flex items-center gap-1">
                        <FileText size={12} />
                        Evidence: {log.evidence}
                      </div>
                    )}
                  </div>
                </motion.div>
              );
            })}
          </AnimatePresence>
          <div ref={endRef} />
        </div>
      </GlassCard>
    </div>
  );
}

AIActivityLog.propTypes = {
  logs: PropTypes.arrayOf(PropTypes.shape({
    time: PropTypes.string,
    level: PropTypes.string,
    message: PropTypes.string,
    evidence: PropTypes.string
  }))
};
