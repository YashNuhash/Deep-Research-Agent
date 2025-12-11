"use client";

import { useState, useRef, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Skeleton } from "@/components/ui/skeleton";
import { Separator } from "@/components/ui/separator";
import {
  ArrowUp,
  Search,
  Sparkles,
  Terminal,
  FileText,
  Loader2,
  CheckCircle2,
  AlertCircle,
  Clock
} from "lucide-react";
import { Markdown } from "@/components/markdown";

interface LogEntry {
  timestamp: string;
  message: string;
}

interface ResearchResult {
  report: string;
  sources: { url: string; reliability: number; agent: string }[];
  metadata: any;
}

export default function ResearchPage() {
  const [query, setQuery] = useState("");
  const [isProcessing, setIsProcessing] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [result, setResult] = useState<ResearchResult | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll logs
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [logs]);

  // Poll for status
  useEffect(() => {
    let interval: NodeJS.Timeout;

    if (sessionId && isProcessing) {
      interval = setInterval(async () => {
        try {
          const res = await fetch(`http://localhost:8000/api/research/${sessionId}`);
          if (res.ok) {
            const data = await res.json();
            setLogs(data.logs || []);

            if (data.status === "completed") {
              setResult(data.result);
              setIsProcessing(false);
              clearInterval(interval);
            } else if (data.status === "failed") {
              setIsProcessing(false);
              clearInterval(interval);
              // Handle error visually
            }
          }
        } catch (error) {
          console.error("Polling error", error);
        }
      }, 2000);
    }

    return () => clearInterval(interval);
  }, [sessionId, isProcessing]);

  const handleSubmit = async (e?: React.FormEvent) => {
    e?.preventDefault();
    if (!query.trim()) return;

    setIsProcessing(true);
    setLogs([]);
    setResult(null);

    const res = await fetch("http://localhost:8000/api/research", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });

    const data = await res.json();
    setSessionId(data.session_id);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="flex h-screen bg-black text-zinc-100 font-sans selection:bg-zinc-800">
      {/* Sidebar (Visual only for now) */}
      <div className="w-[260px] hidden md:flex flex-col border-r border-zinc-900 bg-black p-4 space-y-4">
        <div className="flex items-center gap-2 px-2 py-1">
          <div className="h-6 w-6 rounded-md bg-zinc-800 flex items-center justify-center">
            <div className="h-3 w-3 rounded-full bg-white/90" />
          </div>
          <span className="font-semibold text-sm tracking-tight text-white/90">Deep Research</span>
        </div>

        <Button variant="outline" className="w-full justify-start gap-2 bg-zinc-900 border-zinc-800 hover:bg-zinc-800 text-zinc-300">
          <Sparkles className="h-4 w-4" />
          New Research
        </Button>

        <div className="space-y-1">
          <p className="text-xs font-medium text-zinc-600 px-2 py-2">Recent</p>
          {/* Mock history */}
          {[1, 2, 3].map((i) => (
            <Button key={i} variant="ghost" className="w-full justify-start h-8 px-2 text-zinc-400 hover:text-zinc-100 hover:bg-zinc-900/50">
              <Clock className="mr-2 h-3 w-3 opacity-70" />
              <span className="truncate text-xs">Research Session #{i}</span>
            </Button>
          ))}
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col relative w-full h-full overflow-hidden">

        {/* Header / Top Bar */}
        <div className="absolute top-0 right-0 p-4 flex gap-2 z-10">
          <Button variant="ghost" className="text-zinc-400 hover:text-white">Feedback</Button>
          <Button variant="ghost" className="text-zinc-400 hover:text-white">History</Button>
        </div>

        <div className="flex-1 overflow-auto">
          {!result && !isProcessing && logs.length === 0 ? (
            // Hero State
            <div className="h-full flex flex-col items-center justify-center p-8 max-w-3xl mx-auto w-full">
              <h1 className="text-4xl md:text-5xl font-bold tracking-tight mb-8 text-transparent bg-clip-text bg-gradient-to-b from-white to-zinc-500 text-center">
                What do you want to research?
              </h1>

              <div className="w-full relative group">
                <div className="absolute -inset-1 rounded-xl bg-gradient-to-r from-zinc-700 via-zinc-600 to-zinc-700 opacity-20 blur group-hover:opacity-40 transition duration-500" />
                <div className="relative bg-black rounded-xl border border-zinc-800 p-2 shadow-2xl">
                  <Textarea
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="Ask Deep Research to investigate..."
                    className="min-h-[60px] w-full resize-none border-0 bg-transparent text-lg placeholder:text-zinc-600 focus-visible:ring-0 px-4 py-3"
                  />
                  <div className="flex justify-between items-center px-2 py-2 mt-2">
                    <div className="flex gap-2">
                      <Button size="icon" variant="ghost" className="h-8 w-8 text-zinc-500 hover:text-zinc-300 rounded-lg">
                        <Search className="h-4 w-4" />
                      </Button>
                    </div>
                    <Button
                      onClick={() => handleSubmit()}
                      disabled={!query.trim()}
                      className="bg-zinc-100 hover:bg-white text-black h-8 w-8 p-0 rounded-lg transition-all"
                    >
                      <ArrowUp className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              </div>

              <div className="mt-8 flex gap-3 text-zinc-500">
                <span className="text-xs bg-zinc-900/50 border border-zinc-800 px-3 py-1 rounded-full hover:border-zinc-700 cursor-pointer transition-colors">Latest AI architectures</span>
                <span className="text-xs bg-zinc-900/50 border border-zinc-800 px-3 py-1 rounded-full hover:border-zinc-700 cursor-pointer transition-colors">Quantum computing trends</span>
                <span className="text-xs bg-zinc-900/50 border border-zinc-800 px-3 py-1 rounded-full hover:border-zinc-700 cursor-pointer transition-colors">CRISPR advancements</span>
              </div>
            </div>
          ) : (
            // Results State
            <div className="max-w-4xl mx-auto p-4 md:p-8 min-h-full">
              {/* Active Task / Status area */}
              <div className="mb-8 space-y-4">
                <h2 className="text-xl font-semibold text-zinc-100">{query}</h2>

                {/* Live Logs */}
                <div className="bg-zinc-900/30 border border-zinc-800 rounded-lg p-0 overflow-hidden">
                  <div className="flex items-center justify-between px-4 py-2 bg-zinc-900/50 border-b border-zinc-800">
                    <span className="text-xs font-mono text-zinc-400 flex items-center gap-2">
                      <Terminal className="h-3 w-3" />
                      AGENT TERMINAL
                    </span>
                    {isProcessing && <Loader2 className="h-3 w-3 animate-spin text-zinc-500" />}
                  </div>
                  <div ref={scrollRef} className="h-48 overflow-y-auto p-4 font-mono text-xs text-zinc-400 space-y-1">
                    {logs.map((log, i) => (
                      <div key={i} className="flex gap-2">
                        <span className="text-zinc-600 shrink-0">{log.timestamp.split('T')[1].split('.')[0]}</span>
                        <span className={log.message.includes("Error") ? "text-red-400" : ""}>{log.message}</span>
                      </div>
                    ))}
                    {logs.length === 0 && <span className="text-zinc-600">Initializing agent...</span>}
                  </div>
                </div>
              </div>

              {/* Final Report */}
              {result && (
                <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-700">
                  <div className="flex items-center gap-2 text-green-400 mb-4">
                    <CheckCircle2 className="h-5 w-5" />
                    <span className="font-medium">Research Complete</span>
                  </div>

                  <Card className="bg-zinc-950 border-zinc-800 text-zinc-300">
                    <CardContent className="prose prose-invert max-w-none pt-6">
                      <div className="markdown-body">
                        <Markdown content={result.report} />
                      </div>
                    </CardContent>
                  </Card>

                  {/* Sources Section */}
                  {result.sources && result.sources.length > 0 && (
                    <Card className="bg-zinc-900/20 border-zinc-800">
                      <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-zinc-300 flex items-center gap-2">
                          <FileText className="h-4 w-4" />
                          Sources ({result.sources.length})
                        </CardTitle>
                      </CardHeader>
                      <CardContent className="space-y-2">
                        {result.sources.slice(0, 10).map((source, i) => (
                          <div key={i} className="flex items-center gap-3 p-2 rounded-lg bg-zinc-900/50 hover:bg-zinc-800/50 transition-colors">
                            <div className={`h-8 w-8 rounded-md flex items-center justify-center text-xs font-bold ${(source.reliability || 0) >= 0.7 ? 'bg-green-500/20 text-green-400' :
                                (source.reliability || 0) >= 0.5 ? 'bg-yellow-500/20 text-yellow-400' :
                                  'bg-zinc-700/50 text-zinc-400'
                              }`}>
                              {Math.round((source.reliability || 0.5) * 100)}
                            </div>
                            <div className="flex-1 min-w-0">
                              <a
                                href={source.url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-sm text-zinc-300 hover:text-white truncate block"
                              >
                                {source.url ? new URL(source.url).hostname.replace('www.', '') : 'Unknown source'}
                              </a>
                              <span className="text-xs text-zinc-500">{source.agent || 'web_search'}</span>
                            </div>
                            <a
                              href={source.url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="text-zinc-500 hover:text-zinc-300"
                            >
                              <ArrowUp className="h-4 w-4 rotate-45" />
                            </a>
                          </div>
                        ))}
                      </CardContent>
                    </Card>
                  )}

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <Card className="bg-zinc-900/20 border-zinc-800">
                      <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-zinc-400">Sources Analyzed</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="text-2xl font-bold text-zinc-100">{result.sources?.length || result.metadata?.validated_findings || 0}</div>
                      </CardContent>
                    </Card>
                    <Card className="bg-zinc-900/20 border-zinc-800">
                      <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-zinc-400">Duration</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="text-2xl font-bold text-zinc-100">{result.metadata?.duration_seconds}s</div>
                      </CardContent>
                    </Card>
                    <Card className="bg-zinc-900/20 border-zinc-800">
                      <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-zinc-400">Iterations</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="text-2xl font-bold text-zinc-100">{result.metadata?.iterations || 3}</div>
                      </CardContent>
                    </Card>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
