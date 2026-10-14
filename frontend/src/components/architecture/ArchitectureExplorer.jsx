import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Layers, Activity, ChevronRight, Cpu } from 'lucide-react';
import GlassCard from '../shared/GlassCard';
import SectionHeader from '../shared/SectionHeader';
import PipelineNode from './PipelineNode';

const PIPELINE_STAGES = [
  { id: 'img', title: 'Image Processing', module: 'OpenCV CLAHE', status: 'SUCCESS', latency: 31, desc: 'Normalizes illumination and extracts spatial regions of interest.' },
  { id: 'ocr', title: 'Optical Character Recognition', module: 'PaddleOCR DB++ / SVTR', status: 'SUCCESS', latency: 143, desc: 'Deep learning models extract text coordinates and raw strings.' },
  { id: 'norm', title: 'Alias Normalization', module: 'AliasNormalizer (O(1))', status: 'SUCCESS', latency: 2, desc: 'Instantly corrects known OCR errors (e.g. buprafens -> Ibuprofen).' },
  { id: 'fuzz', title: 'Fuzzy Validation', module: 'RapidFuzz WRatio', status: 'SUCCESS', latency: 7, desc: 'Matches extracted candidates against the OpenFDA dataset.' },
  { id: 'clin', title: 'Clinical Intelligence', module: 'Safety Rules Engine', status: 'SUCCESS', latency: 5, desc: 'Validates dosages, interactions, and generates the final clinical report.' },
];

export default function ArchitectureExplorer() {
  const [activeNode, setActiveNode] = useState(PIPELINE_STAGES[0]);

  return (
    <div className="p-6 flex-1 flex flex-col gap-6 max-w-7xl mx-auto w-full">
      <div className="mb-4">
        <h2 className="text-2xl font-bold mb-1">Architecture Explorer</h2>
        <p className="text-muted text-sm">Interactive view of the deterministic pipeline flow.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 flex-1">
        
        {/* LEFT: Pipeline Flow */}
        <GlassCard className="p-6 flex flex-col">
          <SectionHeader icon={<Layers size={16} />} title="Deterministic Execution Cascade" />
          
          <div className="relative flex flex-col gap-4 mt-6 flex-1">
            {/* Animated Background Line connecting nodes */}
            <div className="absolute left-[50%] top-4 bottom-4 w-0.5 bg-panel-border -translate-x-1/2 z-0" />
            <motion.div 
              className="absolute left-[50%] top-4 w-0.5 bg-primary -translate-x-1/2 z-0"
              initial={{ height: 0 }}
              animate={{ height: '100%' }}
              transition={{ duration: 2, ease: "easeInOut" }}
            />

            {PIPELINE_STAGES.map((stage, idx) => (
              <motion.div 
                key={stage.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: idx * 0.3 }}
                className="relative z-10 w-full"
              >
                <PipelineNode 
                  title={stage.title}
                  module={stage.module}
                  status={stage.status}
                  latency={stage.latency}
                  isActive={activeNode.id === stage.id}
                  onClick={() => setActiveNode(stage)}
                />
              </motion.div>
            ))}
          </div>
        </GlassCard>

        {/* RIGHT: Node Inspector */}
        <div className="flex flex-col gap-6">
          <GlassCard className="p-6">
            <SectionHeader icon={<Cpu size={16} />} title="Module Inspector" />
            <motion.div 
              key={activeNode.id}
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              className="mt-6 flex flex-col gap-4"
            >
              <div>
                <h3 className="text-xl font-bold text-main">{activeNode.title}</h3>
                <span className="font-mono text-sm text-primary">{activeNode.module}</span>
              </div>
              
              <div className="p-4 bg-slate-50 border border-slate-200 rounded-md mt-2">
                <p className="text-sm text-slate-700 leading-relaxed">
                  {activeNode.desc}
                </p>
              </div>
              
              <div className="grid grid-cols-2 gap-4 mt-4">
                <div className="p-4 bg-white border border-slate-200 rounded-md shadow-sm flex flex-col gap-1">
                  <span className="text-xs uppercase text-muted font-bold tracking-wider">Execution Latency</span>
                  <span className="font-mono text-lg font-bold text-slate-900">{activeNode.latency}ms</span>
                </div>
                <div className="p-4 bg-white border border-slate-200 rounded-md shadow-sm flex flex-col gap-1">
                  <span className="text-xs uppercase text-muted font-bold tracking-wider">Module Status</span>
                  <span className="font-mono text-lg font-bold text-safe">{activeNode.status}</span>
                </div>
              </div>
            </motion.div>
          </GlassCard>
          
          {/* Data Flow Visualization */}
          <GlassCard className="p-6 flex-1 flex flex-col">
            <SectionHeader icon={<Activity size={16} />} title="Data Transformation" />
            <div className="flex-1 flex items-center justify-center min-h-[150px]">
               <motion.div 
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  key={`flow-${activeNode.id}`}
                  className="flex items-center gap-3 text-sm text-slate-600 font-mono"
               >
                 <span className="p-3 bg-slate-50 rounded-md border border-slate-200">Input Payload</span>
                 <ChevronRight className="text-primary" size={18} />
                 <span className="p-3 bg-teal-50 rounded-md border border-teal-600 text-teal-900 font-semibold">Processing...</span>
                 <ChevronRight className="text-primary" size={18} />
                 <span className="p-3 bg-slate-50 rounded-md border border-slate-200">Output Object</span>
               </motion.div>
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  );
}
