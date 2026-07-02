import React from \"react\";

export const Card = ({ className = \"\", children, ...props }) => (
  <div
    className={`bg-[#121214] border border-zinc-800 rounded-sm ${className}`}
    {...props}
  >
    {children}
  </div>
);

export const Stat = ({ label, value, unit, accent = \"text-white\", testId }) => (
  <div className=\"px-5 py-4 border border-zinc-800 bg-[#121214] rounded-sm\">
    <div className=\"text-[10px] font-mono uppercase tracking-widest text-zinc-500 mb-2\">
      {label}
    </div>
    <div className=\"flex items-baseline gap-1.5\">
      <div data-testid={testId} className={`text-3xl font-mono font-medium tracking-tight ${accent}`}>
        {value}
      </div>
      {unit && <div className=\"text-xs font-mono text-zinc-500\">{unit}</div>}
    </div>
  </div>
);

export const SectionTitle = ({ kicker, children, right }) => (
  <div className=\"flex items-end justify-between mb-4\">
    <div>
      {kicker && (
        <div className=\"text-[10px] font-mono uppercase tracking-widest text-cyan-accent mb-1\">
          {kicker}
        </div>
      )}
      <h2 className=\"text-xl md:text-2xl font-heading font-semibold tracking-tight\">
        {children}
      </h2>
    </div>
    {right}
  </div>
);

export const RiskBadge = ({ band }) => {
  const map = {
    LOW: \"text-signal-green border-signal-green/40 bg-signal-green/10\",
    MEDIUM: \"text-signal-yellow border-signal-yellow/40 bg-signal-yellow/10\",
    HIGH: \"text-signal-red border-signal-red/40 bg-signal-red/10\",
  };
  return (
    <span
      className={`text-[10px] font-mono uppercase tracking-widest px-2 py-0.5 border rounded-sm ${map[band] || \"\"}`}
    >
      {band}
    </span>
  );
};
"