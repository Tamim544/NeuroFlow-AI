"use client";

import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Brain, Terminal, Database, Code, Activity, Sparkles, Send, FileText, CheckCircle2, XCircle } from "lucide-react";

export default function Home() {
  const [query, setQuery] = useState("");
  const [isProcessing, setIsProcessing] = useState(false);
  const [logs, setLogs] = useState<{ id: string; text: string; type: string }[]>([]);
  const [plan, setPlan] = useState<string[]>([]);
  const [dataset, setDataset] = useState("");
  const [generatedCode, setGeneratedCode] = useState("");
  const [results, setResults] = useState<any>(null);
  const [report, setReport] = useState("");
  const [progress, setProgress] = useState(0);
  const [isPaused, setIsPaused] = useState(false);

  const scrollRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [logs]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    // Reset state
    setIsProcessing(true);
    setLogs([{ id: Date.now().toString(), text: `Starting research for: "${query}"`, type: "info" }]);
    setPlan([]);
    setDataset("");
    setGeneratedCode("");
    setResults(null);
    setReport("");
    setProgress(10);
    setIsPaused(false);

    // Initialize WebSocket
    const ws = new WebSocket("ws://localhost:8000/ws/research");
    wsRef.current = ws;

    ws.onopen = () => {
      ws.send(JSON.stringify({ query }));
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);

      if (data.type === "info" || data.type === "error" || data.type === "completed") {
        setLogs((prev) => [...prev, { id: Date.now().toString() + Math.random(), text: data.message, type: data.type }]);
        if (data.type === "completed") {
          setIsProcessing(false);
          setProgress(100);
        }
        if (data.type === "error") {
          setIsProcessing(false);
        }
      } else if (data.type === "paused") {
        setLogs((prev) => [...prev, { id: Date.now().toString() + Math.random(), text: data.message, type: "info" }]);
        setIsPaused(true);
      } else if (data.type === "agent_update") {
        const { step, agent, state_update } = data;
        
        setLogs((prev) => [...prev, { 
          id: Date.now().toString() + Math.random(), 
          text: `[${agent.toUpperCase()}] Executed successfully.`, 
          type: "success" 
        }]);

        setProgress((prev) => Math.min(prev + 20, 90));

        if (state_update.plan) setPlan(state_update.plan);
        if (state_update.dataset) setDataset(state_update.dataset);
        if (state_update.code) setGeneratedCode(state_update.code);
        if (state_update.results) setResults(state_update.results);
        if (state_update.report) setReport(state_update.report);
      }
    };

    ws.onclose = () => {
      setIsProcessing(false);
    };
  };

  const handleApprove = () => {
    if (wsRef.current) {
      wsRef.current.send(JSON.stringify({ action: "approve" }));
      setIsPaused(false);
    }
  };

  const handleReject = () => {
    if (wsRef.current) {
      wsRef.current.send(JSON.stringify({ action: "reject" }));
      setIsPaused(false);
      setIsProcessing(false);
    }
  };

  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-50 p-4 md:p-8 font-sans selection:bg-indigo-500/30">
      <div className="max-w-6xl mx-auto space-y-8">
        
        {/* Header */}
        <header className="flex flex-col items-center justify-center text-center space-y-4 py-8">
          <div className="inline-flex items-center justify-center p-3 bg-indigo-500/10 rounded-2xl ring-1 ring-indigo-500/20 mb-2">
            <Brain className="w-8 h-8 text-indigo-400" />
          </div>
          <h1 className="text-4xl md:text-5xl font-bold tracking-tight bg-gradient-to-br from-white to-neutral-500 bg-clip-text text-transparent">
            NeuroFlow AI
          </h1>
          <p className="text-neutral-400 max-w-2xl text-lg">
            Autonomous Multi-Agent Platform for Scientific Research
          </p>
        </header>

        {/* Input Section */}
        <Card className="bg-neutral-900/50 border-neutral-800 backdrop-blur-xl">
          <CardContent className="p-6">
            <form onSubmit={handleSubmit} className="flex gap-4">
              <Input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g. Predict breast cancer using the UCI dataset..."
                className="bg-neutral-950 border-neutral-800 text-neutral-100 h-14 text-lg focus-visible:ring-indigo-500"
                disabled={isProcessing}
              />
              <Button 
                type="submit" 
                disabled={isProcessing || !query.trim()} 
                className="h-14 px-8 bg-indigo-600 hover:bg-indigo-500 text-white transition-all"
              >
                {isProcessing ? (
                  <Activity className="w-5 h-5 animate-pulse" />
                ) : (
                  <>
                    <Sparkles className="w-5 h-5 mr-2" /> Start
                  </>
                )}
              </Button>
            </form>
            {isProcessing && (
              <div className="mt-6 space-y-2">
                <div className="flex justify-between text-xs text-neutral-400 font-medium">
                  <span>Agent Workflow in Progress</span>
                  <span>{progress}%</span>
                </div>
                <Progress value={progress} className="h-1 bg-neutral-800" indicatorColor="bg-indigo-500" />
              </div>
            )}
          </CardContent>
        </Card>

        {/* Dashboard Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          
          {/* Logs Terminal */}
          <Card className="lg:col-span-1 bg-neutral-900/50 border-neutral-800 backdrop-blur-xl flex flex-col h-[500px]">
            <CardHeader className="border-b border-neutral-800 pb-4">
              <CardTitle className="text-sm font-medium flex items-center text-neutral-300">
                <Terminal className="w-4 h-4 mr-2" /> Live Agent Logs
              </CardTitle>
            </CardHeader>
            <CardContent className="flex-1 p-0 overflow-hidden relative">
              <ScrollArea className="h-full w-full p-4">
                <div className="space-y-3 font-mono text-sm">
                  <AnimatePresence initial={false}>
                    {logs.map((log) => (
                      <motion.div
                        key={log.id}
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        className={`flex gap-3 items-start ${
                          log.type === "error" ? "text-red-400" :
                          log.type === "success" ? "text-emerald-400" :
                          "text-neutral-400"
                        }`}
                      >
                        <span className="shrink-0 text-neutral-600">»</span>
                        <span>{log.text}</span>
                      </motion.div>
                    ))}
                  </AnimatePresence>
                  <div ref={scrollRef} />
                </div>
              </ScrollArea>
            </CardContent>
          </Card>

          {/* Results Area */}
          <div className="lg:col-span-2 space-y-6">
            
            {/* Plan & Dataset */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <Card className="bg-neutral-900/50 border-neutral-800">
                <CardHeader>
                  <CardTitle className="text-sm font-medium flex items-center text-neutral-300">
                    <Brain className="w-4 h-4 mr-2" /> Execution Plan
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {plan.length > 0 ? (
                    <ul className="space-y-2">
                      {plan.map((step, idx) => (
                        <motion.li 
                          initial={{ opacity: 0, x: -10 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: idx * 0.1 }}
                          key={idx} 
                          className="flex items-center text-sm text-neutral-300"
                        >
                          <span className="w-5 h-5 flex items-center justify-center rounded-full bg-neutral-800 text-xs mr-3 text-neutral-400">{idx + 1}</span>
                          {step}
                        </motion.li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-sm text-neutral-600">Waiting for Planner Agent...</p>
                  )}
                </CardContent>
              </Card>

              <Card className="bg-neutral-900/50 border-neutral-800">
                <CardHeader>
                  <CardTitle className="text-sm font-medium flex items-center text-neutral-300">
                    <Database className="w-4 h-4 mr-2" /> Dataset Sourced
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {dataset ? (
                    <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }}>
                      <Badge variant="outline" className="bg-indigo-500/10 text-indigo-400 border-indigo-500/20 text-sm py-1.5 px-3">
                        {dataset}
                      </Badge>
                      <p className="mt-3 text-sm text-neutral-400">Ready for preprocessing.</p>
                    </motion.div>
                  ) : (
                    <p className="text-sm text-neutral-600">Waiting for Dataset Agent...</p>
                  )}
                </CardContent>
              </Card>
            </div>

            {/* Code & Execution */}
            <Card className="bg-neutral-900/50 border-neutral-800">
              <CardHeader>
                <CardTitle className="text-sm font-medium flex items-center text-neutral-300">
                  <Code className="w-4 h-4 mr-2" /> Pipeline Code & Results
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {generatedCode ? (
                  <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-4">
                    <div className="rounded-lg bg-neutral-950 p-4 border border-neutral-800 overflow-x-auto">
                      <pre className="text-xs text-neutral-300 font-mono">
                        <code>{generatedCode}</code>
                      </pre>
                    </div>
                    
                    {isPaused && (
                      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="p-4 rounded-lg border border-amber-500/30 bg-amber-500/10">
                        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
                          <div>
                            <h4 className="text-sm font-semibold text-amber-500 flex items-center">
                              <Activity className="w-4 h-4 mr-2" /> Human-in-the-Loop Gate
                            </h4>
                            <p className="text-xs text-amber-400/80 mt-1">Please review the generated code above before allowing execution.</p>
                          </div>
                          <div className="flex gap-3">
                            <Button variant="outline" size="sm" onClick={handleReject} className="border-red-500/30 hover:bg-red-500/20 text-red-400">
                              <XCircle className="w-4 h-4 mr-2" /> Reject
                            </Button>
                            <Button size="sm" onClick={handleApprove} className="bg-amber-600 hover:bg-amber-500 text-white">
                              <CheckCircle2 className="w-4 h-4 mr-2" /> Approve & Execute
                            </Button>
                          </div>
                        </div>
                      </motion.div>
                    )}
                    
                    {results && (
                      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="rounded-lg bg-emerald-500/10 border border-emerald-500/20 p-4">
                        <h4 className="text-xs font-semibold text-emerald-500 uppercase tracking-wider mb-2">Execution Output</h4>
                        <pre className="text-sm text-emerald-400 font-mono whitespace-pre-wrap">
                          {results.output || "No output returned."}
                        </pre>
                      </motion.div>
                    )}
                  </motion.div>
                ) : (
                  <p className="text-sm text-neutral-600">Waiting for Coding Agent...</p>
                )}
              </CardContent>
            </Card>

            {/* Research Report */}
            {report && (
              <Card className="bg-neutral-900/50 border-neutral-800">
                <CardHeader>
                  <CardTitle className="text-sm font-medium flex items-center text-neutral-300">
                    <FileText className="w-4 h-4 mr-2" /> Generated Research Report
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="prose prose-invert prose-sm max-w-none">
                    <div className="whitespace-pre-wrap text-neutral-300 font-serif leading-relaxed">
                      {report}
                    </div>
                  </motion.div>
                </CardContent>
              </Card>
            )}

          </div>
        </div>

      </div>
    </div>
  );
}
