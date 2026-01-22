import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { alertsApi } from '../services/api'
import { AlertTriangle, CheckCircle, Clock } from 'lucide-react'
import { format } from 'date-fns'

export default function Alerts() {
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['alerts'],
    queryFn: () => alertsApi.list().then(r => r.data)
  })

  const acknowledgeMutation = useMutation({
    mutationFn: (id: string) => alertsApi.acknowledge(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['alerts'] })
  })

  const resolveMutation = useMutation({
    mutationFn: (id: string) => alertsApi.resolve(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['alerts'] })
  })

  const severityColors = {
    critical: 'bg-red-500/20 border-red-500/50 text-red-400',
    error: 'bg-red-500/20 border-red-500/50 text-red-400',
    warning: 'bg-yellow-500/20 border-yellow-500/50 text-yellow-400',
    info: 'bg-blue-500/20 border-blue-500/50 text-blue-400',
  }

  const statusColors = {
    active: 'bg-red-500',
    acknowledged: 'bg-yellow-500',
    resolved: 'bg-green-500',
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Alerts</h1>
          <p className="text-slate-400">
            {data?.active_count || 0} active, {data?.critical_count || 0} critical
          </p>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4">
        <div className="card text-center">
          <AlertTriangle className="h-8 w-8 text-red-400 mx-auto mb-2" />
          <p className="text-3xl font-bold text-white">{data?.active_count || 0}</p>
          <p className="text-slate-400 text-sm">Active</p>
        </div>
        <div className="card text-center">
          <Clock className="h-8 w-8 text-yellow-400 mx-auto mb-2" />
          <p className="text-3xl font-bold text-white">{data?.critical_count || 0}</p>
          <p className="text-slate-400 text-sm">Critical</p>
        </div>
        <div className="card text-center">
          <CheckCircle className="h-8 w-8 text-green-400 mx-auto mb-2" />
          <p className="text-3xl font-bold text-white">{data?.total || 0}</p>
          <p className="text-slate-400 text-sm">Total</p>
        </div>
      </div>

      {/* Alert List */}
      {isLoading ? (
        <div className="text-center py-12 text-slate-400">Loading...</div>
      ) : data?.items?.length ? (
        <div className="space-y-4">
          {data.items.map((alert: Record<string, unknown>) => (
            <div
              key={alert.id as string}
              className={`card border ${severityColors[alert.severity as keyof typeof severityColors] || severityColors.info}`}
            >
              <div className="flex items-start gap-4">
                <div className={`w-2 h-2 rounded-full mt-2 ${statusColors[alert.status as keyof typeof statusColors] || 'bg-slate-500'}`} />
                <div className="flex-1 min-w-0">
                  <div className="flex items-start justify-between">
                    <div>
                      <h3 className="text-white font-medium">{alert.title as string}</h3>
                      <p className="text-sm text-slate-400">{alert.instrument_name as string}</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className={`px-2 py-1 rounded text-xs ${severityColors[alert.severity as keyof typeof severityColors] || severityColors.info}`}>
                        {alert.severity as string}
                      </span>
                      <span className="px-2 py-1 rounded text-xs bg-slate-700 text-slate-300">
                        {alert.status as string}
                      </span>
                    </div>
                  </div>
                  {alert.message && (
                    <p className="text-sm text-slate-300 mt-2">{alert.message as string}</p>
                  )}
                  <div className="flex items-center gap-4 mt-3 text-xs text-slate-400">
                    <span>{format(new Date(alert.created_at as string), 'MMM d, yyyy HH:mm')}</span>
                    {alert.status === 'active' && (
                      <div className="flex gap-2">
                        <button
                          onClick={() => acknowledgeMutation.mutate(alert.id as string)}
                          className="text-yellow-400 hover:text-yellow-300"
                        >
                          Acknowledge
                        </button>
                        <button
                          onClick={() => resolveMutation.mutate(alert.id as string)}
                          className="text-green-400 hover:text-green-300"
                        >
                          Resolve
                        </button>
                      </div>
                    )}
                    {alert.status === 'acknowledged' && (
                      <button
                        onClick={() => resolveMutation.mutate(alert.id as string)}
                        className="text-green-400 hover:text-green-300"
                      >
                        Resolve
                      </button>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="card text-center py-12">
          <CheckCircle className="h-12 w-12 text-green-400 mx-auto mb-4" />
          <p className="text-white text-lg">All clear!</p>
          <p className="text-slate-400">No alerts at this time</p>
        </div>
      )}
    </div>
  )
}
