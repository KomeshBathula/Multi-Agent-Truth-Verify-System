'use client';

import { useState } from 'react';
import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell
} from 'recharts';
import { 
  TrendingUp, Activity, Target, Database, Brain, 
  CheckCircle2, AlertTriangle, Zap
} from 'lucide-react';

interface AnalyticsData {
  totalQueries: number;
  averageConfidence: number;
  correctedAnswersPercent: number;
  criticActivity: {
    flawsFound: number;
    flawsResolved: number;
    averageFlawsPerQuery: number;
  };
  recentQueries: {
    timestamp: string;
    confidence: number;
    improved: boolean;
  }[];
  claimStats: {
    supported: number;
    unsupported: number;
    conflicting: number;
    insufficient: number;
  };
}

interface AnalyticsDashboardProps {
  onClose: () => void;
}

// Simulated analytics data - In production, this would come from a backend endpoint
const generateAnalyticsData = (): AnalyticsData => {
  const recentQueries = Array.from({ length: 7 }, (_, i) => ({
    timestamp: new Date(Date.now() - i * 24 * 60 * 60 * 1000).toLocaleDateString('en-US', { weekday: 'short' }),
    confidence: Math.random() * 0.4 + 0.5,
    improved: Math.random() > 0.3,
  })).reverse();

  return {
    totalQueries: Math.floor(Math.random() * 100) + 50,
    averageConfidence: Math.random() * 0.3 + 0.55,
    correctedAnswersPercent: Math.random() * 40 + 40,
    criticActivity: {
      flawsFound: Math.floor(Math.random() * 200) + 100,
      flawsResolved: Math.floor(Math.random() * 150) + 50,
      averageFlawsPerQuery: Math.random() * 3 + 2,
    },
    recentQueries,
    claimStats: {
      supported: Math.floor(Math.random() * 300) + 200,
      unsupported: Math.floor(Math.random() * 100) + 50,
      conflicting: Math.floor(Math.random() * 50) + 10,
      insufficient: Math.floor(Math.random() * 80) + 30,
    },
  };
};

export default function AnalyticsDashboard({ onClose }: AnalyticsDashboardProps) {
  // Initialize with data immediately to avoid effect setState issue
  const [data] = useState<AnalyticsData>(() => generateAnalyticsData());

  const pieData = [
    { name: 'Supported', value: data.claimStats.supported, color: '#22C55E' },
    { name: 'Unsupported', value: data.claimStats.unsupported, color: '#EF4444' },
    { name: 'Conflicting', value: data.claimStats.conflicting, color: '#F97316' },
    { name: 'Insufficient', value: data.claimStats.insufficient, color: '#94A3B8' },
  ];

  const lineData = data.recentQueries.map(q => ({
    name: q.timestamp,
    confidence: Math.round(q.confidence * 100),
  }));

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4 overflow-y-auto">
      <div className="bg-white rounded-3xl shadow-2xl max-w-6xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="sticky top-0 bg-gradient-to-r from-indigo-600 to-purple-600 rounded-t-3xl px-8 py-6 text-white">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="p-3 bg-white/20 rounded-2xl backdrop-blur-sm">
                <Activity className="w-8 h-8" />
              </div>
              <div>
                <h2 className="text-2xl font-black uppercase tracking-tight">System Analytics</h2>
                <p className="text-white/70 text-sm">Multi-Agent Performance Dashboard</p>
              </div>
            </div>
            <button 
              onClick={onClose}
              className="px-4 py-2 bg-white/20 hover:bg-white/30 rounded-xl font-bold text-sm uppercase tracking-widest transition-colors"
            >
              Close
            </button>
          </div>
        </div>

        <div className="p-8 space-y-8">
          {/* KPI Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-2xl p-5 border border-blue-200">
              <div className="flex items-center gap-3 mb-3">
                <div className="p-2 bg-blue-500 rounded-xl text-white">
                  <Brain className="w-5 h-5" />
                </div>
                <span className="text-xs font-bold uppercase tracking-widest text-blue-600">Total Queries</span>
              </div>
              <div className="text-4xl font-black text-blue-700">{data.totalQueries}</div>
              <p className="text-xs text-blue-500 mt-1">Processed this session</p>
            </div>

            <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-2xl p-5 border border-green-200">
              <div className="flex items-center gap-3 mb-3">
                <div className="p-2 bg-green-500 rounded-xl text-white">
                  <Target className="w-5 h-5" />
                </div>
                <span className="text-xs font-bold uppercase tracking-widest text-green-600">Avg Confidence</span>
              </div>
              <div className="text-4xl font-black text-green-700">{Math.round(data.averageConfidence * 100)}%</div>
              <p className="text-xs text-green-500 mt-1">Across all queries</p>
            </div>

            <div className="bg-gradient-to-br from-purple-50 to-purple-100 rounded-2xl p-5 border border-purple-200">
              <div className="flex items-center gap-3 mb-3">
                <div className="p-2 bg-purple-500 rounded-xl text-white">
                  <TrendingUp className="w-5 h-5" />
                </div>
                <span className="text-xs font-bold uppercase tracking-widest text-purple-600">Corrected</span>
              </div>
              <div className="text-4xl font-black text-purple-700">{Math.round(data.correctedAnswersPercent)}%</div>
              <p className="text-xs text-purple-500 mt-1">Improved in Round 2</p>
            </div>

            <div className="bg-gradient-to-br from-red-50 to-red-100 rounded-2xl p-5 border border-red-200">
              <div className="flex items-center gap-3 mb-3">
                <div className="p-2 bg-red-500 rounded-xl text-white">
                  <AlertTriangle className="w-5 h-5" />
                </div>
                <span className="text-xs font-bold uppercase tracking-widest text-red-600">Critic Activity</span>
              </div>
              <div className="text-4xl font-black text-red-700">{data.criticActivity.flawsFound}</div>
              <p className="text-xs text-red-500 mt-1">Flaws identified</p>
            </div>
          </div>

          {/* Charts Section */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Confidence Trend */}
            <div className="bg-gray-50 rounded-2xl p-6 border border-gray-200">
              <div className="flex items-center gap-2 mb-6">
                <Zap className="w-5 h-5 text-indigo-500" />
                <h3 className="font-bold text-gray-900">Confidence Trend (7 Days)</h3>
              </div>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={lineData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                    <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                    <Tooltip 
                      formatter={(value) => [`${value}%`, 'Confidence']}
                      contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)' }}
                    />
                    <Line 
                      type="monotone" 
                      dataKey="confidence" 
                      stroke="#6366F1" 
                      strokeWidth={3}
                      dot={{ fill: '#6366F1', strokeWidth: 2, r: 4 }}
                      activeDot={{ r: 6 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Claim Distribution */}
            <div className="bg-gray-50 rounded-2xl p-6 border border-gray-200">
              <div className="flex items-center gap-2 mb-6">
                <Database className="w-5 h-5 text-green-500" />
                <h3 className="font-bold text-gray-900">Claim Verification Distribution</h3>
              </div>
              <div className="h-64 flex items-center justify-center">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={pieData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={90}
                      paddingAngle={3}
                      dataKey="value"
                    >
                      {pieData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip 
                      formatter={(value, name) => [`${value} claims`, name]}
                      contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)' }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div className="flex flex-wrap justify-center gap-4 mt-4">
                {pieData.map((item) => (
                  <div key={item.name} className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full" style={{ backgroundColor: item.color }} />
                    <span className="text-xs font-medium text-gray-600">{item.name}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Critic Performance */}
          <div className="bg-gradient-to-br from-red-50 to-orange-50 rounded-2xl p-6 border border-red-200">
            <div className="flex items-center gap-2 mb-6">
              <AlertTriangle className="w-5 h-5 text-red-500" />
              <h3 className="font-bold text-gray-900">Critic Agent Performance</h3>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="bg-white rounded-xl p-4 text-center shadow-sm">
                <div className="text-3xl font-black text-red-600">{data.criticActivity.flawsFound}</div>
                <div className="text-xs font-bold uppercase tracking-widest text-gray-500 mt-1">Total Flaws Found</div>
              </div>
              <div className="bg-white rounded-xl p-4 text-center shadow-sm">
                <div className="text-3xl font-black text-green-600">{data.criticActivity.flawsResolved}</div>
                <div className="text-xs font-bold uppercase tracking-widest text-gray-500 mt-1">Flaws Resolved</div>
              </div>
              <div className="bg-white rounded-xl p-4 text-center shadow-sm">
                <div className="text-3xl font-black text-orange-600">{data.criticActivity.averageFlawsPerQuery.toFixed(1)}</div>
                <div className="text-xs font-bold uppercase tracking-widest text-gray-500 mt-1">Avg Flaws/Query</div>
              </div>
            </div>
            <div className="mt-6">
              <div className="flex justify-between text-xs font-bold text-gray-500 mb-2">
                <span>Resolution Rate</span>
                <span>{Math.round((data.criticActivity.flawsResolved / data.criticActivity.flawsFound) * 100)}%</span>
              </div>
              <div className="w-full h-3 bg-white rounded-full overflow-hidden">
                <div 
                  className="h-full bg-gradient-to-r from-green-400 to-green-600 transition-all duration-1000"
                  style={{ width: `${(data.criticActivity.flawsResolved / data.criticActivity.flawsFound) * 100}%` }}
                />
              </div>
            </div>
          </div>

          {/* Performance Insights */}
          <div className="bg-indigo-900 rounded-2xl p-6 text-white">
            <div className="flex items-center gap-2 mb-4">
              <CheckCircle2 className="w-5 h-5 text-indigo-300" />
              <h3 className="font-bold">System Insights</h3>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
              <div className="bg-white/10 rounded-xl p-4">
                <p className="text-indigo-200 text-xs uppercase tracking-widest mb-2">Key Finding</p>
                <p className="text-white/90">
                  Multi-round debate improved answer quality by <strong>{Math.round(data.correctedAnswersPercent)}%</strong> of queries,
                  demonstrating the value of adversarial evaluation.
                </p>
              </div>
              <div className="bg-white/10 rounded-xl p-4">
                <p className="text-indigo-200 text-xs uppercase tracking-widest mb-2">Recommendation</p>
                <p className="text-white/90">
                  {data.averageConfidence < 0.6 
                    ? "Consider using Strict Mode for higher scrutiny on complex claims."
                    : "Current confidence levels are healthy. Continue with Debate Mode for balanced analysis."}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
