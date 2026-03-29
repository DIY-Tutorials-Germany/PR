"use client";

import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { formatTimestamp } from "@/lib/utils";
import type { Peak, TimelinePoint } from "@/lib/api/types";

interface TimelineChartProps {
  data: TimelinePoint[];
  peaks?: Peak[];
  height?: number;
}

const METRIC_COLORS: Record<string, string> = {
  attention: "#6C63FF",
  emotion: "#FF6384",
  memory: "#4BC0C0",
  cognitive_load: "#FFCE56",
  decision: "#9966FF",
};

export default function TimelineChart({
  data,
  peaks,
  height = 300,
}: TimelineChartProps) {
  const chartData = data.map((point) => ({
    ...point,
    time: formatTimestamp(point.timestamp_ms),
  }));

  return (
    <div className="glass-card p-6">
      <h3 className="text-sm font-medium text-text-secondary mb-4 uppercase tracking-wider">
        Cognitive Timeline
      </h3>
      <ResponsiveContainer width="100%" height={height}>
        <AreaChart data={chartData}>
          <defs>
            {Object.entries(METRIC_COLORS).map(([key, color]) => (
              <linearGradient
                key={key}
                id={`gradient-${key}`}
                x1="0"
                y1="0"
                x2="0"
                y2="1"
              >
                <stop offset="5%" stopColor={color} stopOpacity={0.3} />
                <stop offset="95%" stopColor={color} stopOpacity={0} />
              </linearGradient>
            ))}
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
          <XAxis
            dataKey="time"
            stroke="#8888A0"
            fontSize={11}
            tickLine={false}
          />
          <YAxis
            domain={[0, 100]}
            stroke="#8888A0"
            fontSize={11}
            tickLine={false}
          />
          <Tooltip
            contentStyle={{
              background: "#1A1A2E",
              border: "1px solid rgba(108,99,255,0.3)",
              borderRadius: "8px",
              color: "#E0E0E0",
            }}
          />
          <Legend />
          {Object.entries(METRIC_COLORS).map(([key, color]) => (
            <Area
              key={key}
              type="monotone"
              dataKey={key}
              stroke={color}
              fill={`url(#gradient-${key})`}
              strokeWidth={2}
              dot={false}
            />
          ))}
          {peaks?.map((peak, i) => (
            <ReferenceLine
              key={i}
              x={formatTimestamp(peak.timestamp_ms)}
              stroke="#FF6384"
              strokeDasharray="3 3"
              label={{
                value: "Peak",
                position: "top",
                fill: "#FF6384",
                fontSize: 10,
              }}
            />
          ))}
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
