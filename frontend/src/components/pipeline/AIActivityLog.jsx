import React, { useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Terminal } from 'lucide-react';

export default function AIActivityLog({ logs }) {
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  const getColor = (level) => {
    switch(level) {
      case 'SUCCESS': return 'var(--safe)';
      case 'WARNING': return 'var(--review)';
      case 'CRITICAL': return 'var(--critical)';
      case 'INFO': default: return 'var(--info)';
    }
  };

  return (
    <div className="glass-panel" style={{ padding: '1rem', display: 'flex', flexDirection: 'column', height: '250px' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem', borderBottom: '1px solid var(--panel-border)', paddingBottom: '0.5rem' }}>
        <Terminal size={18} className="text-muted" />
        <h3 className="font-semibold text-sm text-muted uppercase tracking-wider">AI Activity Log</h3>
      </div>
      
      <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.5rem', fontFamily: 'monospace', fontSize: '0.8rem' }}>
        <AnimatePresence initial={false}>
          {logs.map((log, i) => (
            <motion.div 
              key={i}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.2 }}
              style={{ display: 'flex', gap: '0.75rem' }}
            >
              <span style={{ color: 'var(--text-muted)' }}>[{log.time}]</span>
              <span style={{ color: getColor(log.level), fontWeight: 'bold' }}>[{log.level}]</span>
              <span style={{ color: 'var(--text-main)' }}>{log.message}</span>
            </motion.div>
          ))}
        </AnimatePresence>
        <div ref={endRef} />
      </div>
    </div>
  );
}
