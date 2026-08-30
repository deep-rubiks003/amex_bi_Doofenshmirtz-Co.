'use client';

import React from 'react';
import { Activity, AlertCircle, Box, ChevronDown, ChevronRight, Database, File, Folder, Info, RefreshCw, X } from 'lucide-react';
import { fetchCatalog } from '../lib/api';
import { TreeNode } from '../types';

const NodeIcon = ({ type }: { type: TreeNode['type'] }) => {
  if (type === 'folder') return <Folder className="w-4 h-4 text-gray-400" strokeWidth={1.5} />;
  if (type === 'database') return <Database className="w-4 h-4 text-gray-400" strokeWidth={1.5} />;
  if (type === 'extension') return <Box className="w-4 h-4 text-gray-400" strokeWidth={1.5} />;
  return <File className="w-4 h-4 text-gray-400" strokeWidth={1.5} />;
};

const TreeItem = ({ node, level = 0, onSelect }: { node: TreeNode; level?: number; onSelect: (node: TreeNode) => void }) => {
  const [isOpen, setIsOpen] = React.useState(true);
  const hasChildren = Boolean(node.children?.length);
  return <div className="select-none">
    <button className="w-full flex items-center py-1.5 px-2 hover:bg-gray-50 rounded-md text-left text-[12px] text-gray-600 font-medium transition-colors group" style={{ paddingLeft: `${level * 12 + 8}px` }} onClick={() => { onSelect(node); if (hasChildren) setIsOpen(!isOpen); }}>
      <span className="w-4 h-4 mr-1 flex items-center justify-center text-gray-400">{hasChildren && (isOpen ? <ChevronDown className="w-3.5 h-3.5" /> : <ChevronRight className="w-3.5 h-3.5" />)}</span>
      <NodeIcon type={node.type} /><span className="ml-2 truncate group-hover:text-gray-900">{node.label}</span>
    </button>
    {hasChildren && isOpen && <div>{node.children!.map((child) => <TreeItem key={child.id} node={child} level={level + 1} onSelect={onSelect} />)}</div>}
  </div>;
};

type CatalogSource = Record<string, unknown>;

const sourceNode = (source: CatalogSource): TreeNode => ({
  id: String(source.id), label: `${String(source.name)} · SQLite`, type: 'database', details: {
    description: `${String(source.name)} is a live catalog entry returned by the FastAPI metadata service.`,
    rows: [
      { label: 'Owner', value: String(source.owner ?? 'Unknown') },
      { label: 'Grain', value: String(source.grain ?? 'Unknown') },
      { label: 'Refresh', value: String(source.refresh ?? 'Unknown') },
      { label: 'Quality', value: String(source.quality ?? 'Unknown') },
      { label: 'Lineage', value: Array.isArray(source.lineage) ? source.lineage.join(', ') : 'Not provided' },
    ],
  },
});

export default function LeftSidebar() {
  const [nodes, setNodes] = React.useState<TreeNode[]>([]);
  const [selectedNode, setSelectedNode] = React.useState<TreeNode | null>(null);
  const [company, setCompany] = React.useState('Zomato Marketplace Intelligence');
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState('');

  const loadCatalog = async () => {
    setLoading(true); setError('');
    try {
      const catalog = await fetchCatalog();
      const context = catalog.context;
      setCompany(String(context.company ?? 'Zomato Marketplace Intelligence'));
      const contextRows = Object.entries(context).filter(([key]) => key !== 'company' && key !== 'description').map(([key, value]) => ({ label: key.replaceAll('_', ' '), value: Array.isArray(value) ? value.join(', ') : String(value) }));
      const kpiNodes = catalog.kpis.map((kpi) => ({ id: `kpi-${String(kpi.id)}`, label: String(kpi.name), type: 'file' as const, details: { description: 'Live KPI semantic contract returned by the backend.', rows: [{ label: 'Formula', value: String(kpi.formula ?? 'Not provided') }, { label: 'Source', value: String(kpi.source_system ?? 'Not provided') }, { label: 'Grain', value: String(kpi.grain ?? 'Not provided') }, { label: 'Threshold', value: String(kpi.materiality_threshold ?? 'Not provided') }, { label: 'Drivers', value: Array.isArray(kpi.drivers) ? kpi.drivers.join(', ') : 'Not provided' }] } }));
      setNodes([
        { id: 'sources', label: 'Data Sources', type: 'folder', children: catalog.sources.map(sourceNode) },
        { id: 'context', label: 'Business Context', type: 'folder', details: { description: String(context.description ?? 'Live company context'), rows: contextRows } },
        { id: 'kpis', label: 'KPI Catalog', type: 'folder', children: kpiNodes },
        { id: 'governance', label: 'Governance & Actions', type: 'folder', details: { description: 'Operational controls connected to the intelligence engine.', rows: [{ label: 'Security', value: 'Persona-based city entitlements' }, { label: 'Evidence', value: 'Source, method, freshness, lineage' }, { label: 'Feedback', value: 'Persisted in SQLite' }] } },
      ]);
    } catch (err) { setError(err instanceof Error ? err.message : 'Catalog unavailable. Start FastAPI.'); }
    finally { setLoading(false); }
  };

  React.useEffect(() => { const timer = window.setTimeout(() => void loadCatalog(), 0); return () => window.clearTimeout(timer); }, []);

  return <div className="w-64 h-screen bg-[#fcfcfc] border-r border-gray-200 flex flex-col">
    <div className="p-5 flex items-center gap-3 bg-[#fcfcfc]"><div className="w-7 h-7 rounded-md bg-white border border-gray-200 flex items-center justify-center shadow-sm"><Activity className="w-4 h-4 text-gray-700" /></div><div className="min-w-0"><h1 className="text-[13px] font-semibold text-gray-900 tracking-tight leading-tight truncate">Intelligence Studio</h1><p className="text-[11px] text-gray-500 font-medium truncate">{company}</p></div></div>
    <div className="flex-1 overflow-y-auto p-3 custom-scrollbar"><div className="flex items-center justify-between mb-3 px-2"><div className="text-[10px] font-bold text-gray-400 uppercase tracking-widest">Explorer</div><button onClick={() => void loadCatalog()} title="Refresh catalog" className="text-gray-400 hover:text-gray-800"><RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} /></button></div>{error && <div className="mx-2 mb-3 rounded-md bg-red-50 border border-red-100 p-2 text-[10px] text-red-700 flex gap-1.5"><AlertCircle className="w-3 h-3 shrink-0" />{error}</div>}{loading && !nodes.length ? <div className="px-2 text-[11px] text-gray-400">Loading Zomato catalog…</div> : nodes.map((node) => <TreeItem key={node.id} node={node} onSelect={setSelectedNode} />)}</div>
    {selectedNode?.details && <div className="border-t border-gray-200 bg-white p-4 max-h-[300px] overflow-y-auto"><div className="flex items-start justify-between gap-3 mb-2"><div className="flex items-center gap-1.5 text-[10px] uppercase tracking-widest font-bold text-gray-400"><Info className="w-3 h-3" /> Details</div><button onClick={() => setSelectedNode(null)} className="text-gray-400 hover:text-gray-800" aria-label="Close details"><X className="w-3.5 h-3.5" /></button></div><div className="text-[12px] font-bold text-gray-900">{selectedNode.label}</div><p className="text-[11px] text-gray-500 leading-relaxed mt-1.5">{selectedNode.details.description}</p><div className="mt-3 space-y-2">{selectedNode.details.rows.map((row) => <div key={row.label} className="flex justify-between gap-3 text-[10px] border-b border-gray-100 pb-1.5"><span className="text-gray-400 capitalize">{row.label}</span><span className="text-right font-medium text-gray-700">{row.value}</span></div>)}</div></div>}
    <div className="p-5 bg-white border-t border-gray-100"><div className="text-[10px] text-gray-400 uppercase font-bold tracking-widest mb-3">Runtime</div><div className="text-[11px] text-gray-600 flex items-center gap-2"><span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />Backend catalog connected</div></div>
  </div>;
}
