import { useEffect } from 'react'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ResponsiveContainer, ReferenceLine
} from 'recharts'
import { useQuery } from '@tanstack/react-query'
import { Activity, AlertTriangle } from 'lucide-react'
import { fetchSensorData } from '@/lib/api'

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-surface border border-border rounded-lg p-3 shadow-card text-xs">
      <p className="text-text-muted mb-2">{label}</p>
      {payload.map((entry: any) => (
        <div key={entry.name} className="flex items-center gap-2 mb-1">
          <div className="w-2 h-2 rounded-full" style={{ background: entry.color }} />
          <span className="text-text-secondary">{entry.name}:</span>
          <span className="text-text-primary font-medium">{entry.value?.toFixed(1)}</span>
          <span className="text-text-muted">{entry.name.includes('Pressure') ? 'bar' : entry.name.includes('H₂S') ? 'ppm' : '°C'}</span>
        </div>
      ))}
    </div>
  )
}

export function SensorChart() {
  const { data, isLoading, refetch } = useQuery({
    queryKey: ['sensors'],
    queryFn: fetchSensorData,
    staleTime: 9_000,
    refetchInterval: 10_000,
  })

  const chartData = data?.data_points?.slice(-24).map((pt) => ({
    time: pt.timestamp.slice(11, 16),
    'Temperature (°C)': pt.temperature,
    'Pressure (bar)': pt.pressure * 10,  // scale for dual-axis visualization
    'H₂S (ppm)': pt.h2s_ppm,
    raw_pressure: pt.pressure,
    _anomaly: pt.temperature > 395 || pt.pressure > 50 || pt.h2s_ppm > 25,
  })) ?? []

  return (
    <div className="card flex flex-col">
      <div className="px-4 py-3.5 border-b border-border flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Activity className="w-4 h-4 text-accent" />
          <div>
            <h3 className="text-sm font-semibold text-text-primary">Live Sensor Feed — CDU-001</h3>
            <p className="text-[11px] text-text-muted">Last 12 hours • Auto-refreshes every 10s</p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          {data?.anomaly_count ? (
            <div className="flex items-center gap-1 text-xs text-warning">
              <AlertTriangle className="w-3 h-3" />
              {data.anomaly_count} anomalies
            </div>
          ) : null}
          <div className="flex items-center gap-1.5 text-[11px] text-text-muted">
            <div className="w-1.5 h-1.5 rounded-full bg-success animate-pulse" />
            Live
          </div>
        </div>
      </div>

      <div className="p-4 flex-1">
        {isLoading ? (
          <div className="h-48 flex items-center justify-center">
            <div className="text-text-muted text-sm animate-pulse">Loading sensor data...</div>
          </div>
        ) : (
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={chartData} margin={{ top: 5, right: 10, left: -10, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#2e3248" vertical={false} />
              <XAxis
                dataKey="time"
                tick={{ fill: '#64748b', fontSize: 10 }}
                tickLine={false}
                axisLine={false}
                interval={3}
              />
              <YAxis
                yAxisId="temp"
                tick={{ fill: '#64748b', fontSize: 10 }}
                tickLine={false}
                axisLine={false}
                domain={['auto', 'auto']}
              />
              <YAxis
                yAxisId="other"
                orientation="right"
                tick={{ fill: '#64748b', fontSize: 10 }}
                tickLine={false}
                axisLine={false}
              />
              <Tooltip content={<CustomTooltip />} />
              <Legend
                wrapperStyle={{ paddingTop: '12px', fontSize: '11px', color: '#94a3b8' }}
                formatter={(value) => <span style={{ color: '#94a3b8' }}>{value}</span>}
              />
              <ReferenceLine yAxisId="temp" y={385} stroke="#ef4444" strokeDasharray="4 4" strokeWidth={1.5} label={{ value: 'T-LIMIT', fill: '#ef4444', fontSize: 9 }} />
              <Line
                yAxisId="temp"
                type="monotone"
                dataKey="Temperature (°C)"
                stroke="#f59e0b"
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 3, fill: '#f59e0b' }}
              />
              <Line
                yAxisId="other"
                type="monotone"
                dataKey="H₂S (ppm)"
                stroke="#8b5cf6"
                strokeWidth={1.5}
                dot={false}
                activeDot={{ r: 3, fill: '#8b5cf6' }}
              />
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  )
}
