'use client';

export default function LoadingState() {
  return (
    <div className="w-full max-w-4xl mx-auto py-12 px-6">
      <div className="space-y-12">
        {/* Header Skeleton */}
        <div className="flex flex-col items-center gap-4 text-center">
          <div className="w-24 h-4 bg-gray-200 rounded-full animate-pulse" />
          <div className="w-64 h-8 bg-gray-200 rounded-lg animate-pulse" />
          <div className="w-48 h-3 bg-gray-200 rounded-full animate-pulse" />
        </div>

        {/* Round Skeleton (Visualizing Thinking) */}
        <div className="space-y-8">
          <div className="flex items-center gap-4">
            <div className="w-full h-px bg-gray-100 flex-1" />
            <div className="px-6 py-1.5 bg-gray-50 border-2 border-gray-100 rounded-full text-[10px] font-black uppercase tracking-widest text-gray-300 animate-pulse">
              Executing Round 1
            </div>
            <div className="w-full h-px bg-gray-100 flex-1" />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="h-48 bg-gray-50 rounded-2xl border-2 border-gray-100 border-dashed animate-pulse flex items-center justify-center">
               <div className="flex flex-col items-center gap-2 opacity-20">
                 <div className="w-8 h-8 rounded-full border-2 border-gray-400 border-t-transparent animate-spin" />
                 <span className="text-[10px] font-bold tracking-widest uppercase">Generator Working</span>
               </div>
            </div>
            <div className="h-48 bg-gray-50 rounded-2xl border-2 border-gray-100 border-dashed animate-pulse flex items-center justify-center">
               <div className="flex flex-col items-center gap-2 opacity-20">
                 <div className="w-8 h-8 rounded-full border-2 border-gray-400 border-t-transparent animate-spin" />
                 <span className="text-[10px] font-bold tracking-widest uppercase">Critic Scrutinizing</span>
               </div>
            </div>
          </div>
        </div>

        <div className="space-y-6">
          <div className="h-6 w-32 bg-gray-200 rounded-full animate-pulse" />
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {[1, 2, 3, 4].map(i => (
              <div key={i} className="h-24 bg-gray-50 rounded-xl border border-gray-100 animate-pulse" />
            ))}
          </div>
        </div>

        {/* Confidence Skeleton */}
        <div className="h-64 bg-gray-50 rounded-3xl border-2 border-gray-100 border-dashed animate-pulse" />
      </div>
    </div>
  );
}
