import { useCallback, useEffect, useMemo, useState } from 'react';
import axios from 'axios';
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  applyEdgeChanges,
  applyNodeChanges,
} from 'reactflow';
import 'reactflow/dist/style.css';

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api';

const KIND_COLORS = {
  py: '#0f766e',
  cpp: '#b45309',
  c: '#b45309',
  h: '#9a3412',
  hpp: '#9a3412',
  js: '#7c2d12',
  jsx: '#c2410c',
  ts: '#0f4c81',
  tsx: '#1d4ed8',
  file: '#475569',
};

function nodeStyleForKind(kind) {
  const accent = KIND_COLORS[kind] || KIND_COLORS.file;
  return {
    background: 'rgba(255, 255, 255, 0.92)',
    border: `1px solid ${accent}`,
    borderRadius: '16px',
    boxShadow: '0 10px 28px rgba(15, 23, 42, 0.12)',
    color: '#0f172a',
    minWidth: '180px',
    padding: '10px 12px',
  };
}

function layoutNodes(nodes) {
  const columns = 4;
  return nodes.map((node, index) => ({
    ...node,
    position: {
      x: (index % columns) * 230,
      y: Math.floor(index / columns) * 140,
    },
    style: nodeStyleForKind(node.data.kind),
  }));
}

function formatKind(kind) {
  return kind ? kind.toUpperCase() : 'FILE';
}

function App() {
  const [nodes, setNodes] = useState([]);
  const [edges, setEdges] = useState([]);
  const [selectedFile, setSelectedFile] = useState(null);
  const [explanation, setExplanation] = useState('');
  const [loadingGraph, setLoadingGraph] = useState(true);
  const [loadingExplanation, setLoadingExplanation] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;

    async function loadGraph() {
      try {
        setLoadingGraph(true);
        const response = await axios.get(`${API_BASE}/repo-map`);

        if (cancelled) {
          return;
        }

        setNodes(layoutNodes(response.data.nodes));
        setEdges(response.data.edges);
        setError('');
      } catch (requestError) {
        if (!cancelled) {
          setError('Failed to load repository graph.');
        }
      } finally {
        if (!cancelled) {
          setLoadingGraph(false);
        }
      }
    }

    loadGraph();

    return () => {
      cancelled = true;
    };
  }, []);

  const onNodesChange = useCallback((changes) => setNodes((currentNodes) => applyNodeChanges(changes, currentNodes)), []);
  const onEdgesChange = useCallback((changes) => setEdges((currentEdges) => applyEdgeChanges(changes, currentEdges)), []);

  const onNodeClick = useCallback(async (_event, node) => {
    setSelectedFile(node.data);
    setExplanation('');
    setLoadingExplanation(true);
    setError('');

    try {
      const response = await axios.post(`${API_BASE}/explain`, null, {
        params: { filepath: node.data.filepath },
      });
      setExplanation(response.data.explanation);
    } catch (requestError) {
      const message = requestError?.response?.data?.detail || 'Failed to generate explanation.';
      setExplanation(message);
    } finally {
      setLoadingExplanation(false);
    }
  }, []);

  const stats = useMemo(
    () => [
      { label: 'Files indexed', value: nodes.length.toString() },
      { label: 'Dependency links', value: edges.length.toString() },
      { label: 'Analyzer', value: 'FastAPI + React Flow' },
    ],
    [nodes.length, edges.length],
  );

  return (
    <div className="app-shell">
      <aside className="ambient ambient-one" />
      <aside className="ambient ambient-two" />

      <header className="hero">
        <div>
          <p className="eyebrow">Codebase explorer</p>
          <h1>Repo Map Explorer</h1>
          <p className="hero-copy">
            Visualize source files, inspect dependencies, and request AI summaries from the connected backend.
          </p>
        </div>

        <div className="stats-grid">
          {stats.map((stat) => (
            <div className="stat-card" key={stat.label}>
              <span>{stat.label}</span>
              <strong>{stat.value}</strong>
            </div>
          ))}
        </div>
      </header>

      <main className="workspace">
        <section className="graph-panel">
          {loadingGraph ? (
            <div className="loading-state">
              <div className="loading-ring" />
              <p>Building the repo graph...</p>
            </div>
          ) : error ? (
            <div className="loading-state error-state">
              <p>{error}</p>
            </div>
          ) : (
            <ReactFlow
              nodes={nodes}
              edges={edges}
              onNodesChange={onNodesChange}
              onEdgesChange={onEdgesChange}
              onNodeClick={onNodeClick}
              fitView
              fitViewOptions={{ padding: 0.2 }}
              defaultEdgeOptions={{ animated: false, style: { stroke: '#94a3b8', strokeWidth: 1.5 } }}
            >
              <Background color="rgba(15, 23, 42, 0.12)" gap={20} />
              <MiniMap
                nodeColor={(node) => KIND_COLORS[node.data.kind] || KIND_COLORS.file}
                maskColor="rgba(255, 255, 255, 0.7)"
              />
              <Controls />
            </ReactFlow>
          )}
        </section>

        <aside className="inspector">
          <div className="inspector-card">
            <p className="panel-label">File details</p>
            {selectedFile ? (
              <div className="file-meta">
                <h2>{selectedFile.label}</h2>
                <div className="chip-row">
                  <span className="chip">{formatKind(selectedFile.kind)}</span>
                  <span className="chip">{selectedFile.loc} LOC</span>
                </div>
                <p className="path-text">{selectedFile.filepath}</p>
                <div className="summary-block">
                  <p className="panel-label">AI summary</p>
                  {loadingExplanation ? <p>Analyzing code...</p> : <p>{explanation}</p>}
                </div>
              </div>
            ) : (
              <div className="empty-state">
                <h2>Select a file node</h2>
                <p>Click any node in the graph to inspect its source location and get a short AI explanation.</p>
              </div>
            )}
          </div>
        </aside>
      </main>
    </div>
  );
}

export default App;