export type Persona = 'Executive' | 'Analyst' | 'Ops Manager';

export type Metric = {
  id: string;
  label: string;
  value: string | number;
  variance: number;
  isAnomaly?: boolean;
  trend: 'up' | 'down' | 'flat';
};

export type CodeCellType = 'python' | 'sql' | 'text' | 'metric' | 'table' | 'chart';

export type CodeCell = {
  id: string;
  type: CodeCellType;
  content: string;
  output?: unknown;
  status: 'idle' | 'running' | 'success' | 'error';
  executionTime?: number; // in ms
};

export type EngineType = 'Deterministic: Z-Score' | 'Deterministic: SQL' | 'LLM Synthesis' | 'Statistical Causality';

export type Driver = {
  name: string;
  impactScore: number; // 0 to 1
  description: string;
};

export type Action = {
  title: string;
  impact: string;
  lever: string;
};

export type CopilotMessage = {
  id: string;
  role: 'user' | 'system'; // Renamed assistant to system for Analysis Log
  content: string; // The core narrative
  timestamp: string;
  confidence: 'High' | 'Medium' | 'Insufficient Evidence';
  reasoningSteps?: string[];
  drivers?: Driver[];
  actions?: Action[];
  sources?: string[]; // E.g., Snowflake, Salesforce KB
  telemetry?: {
    latencyMs: number;
    tokens: number;
    engineUsed: EngineType;
    costUsd: number;
  };
  feedbackState?: 'none' | 'upvoted' | 'downvoted';
};

export type DataSource = {
  id: string;
  name: string;
  type: 'postgres' | 'snowflake' | 'bigquery' | 'csv';
  status: 'connected' | 'disconnected' | 'error';
};

export type TreeNode = {
  id: string;
  label: string;
  type: 'folder' | 'file' | 'database' | 'table' | 'skill' | 'memory' | 'extension';
  children?: TreeNode[];
  details?: {
    description: string;
    rows: Array<{ label: string; value: string }>;
  };
};
