export function activate({ apiVersion, React, Chart, LoadingState, ErrorState, NoData, Link, get }) {
  if (apiVersion !== 1) throw new Error('Unsupported frontend API')
  const { createElement: h, useEffect, useMemo, useState } = React

  function useSeries() {
    const [state, setState] = useState({})
    useEffect(() => {
      const abort = new AbortController()
      const refresh = () => get('/series', abort.signal).then(data => {
        if (!abort.signal.aborted) setState({ data })
      }).catch(error => {
        if (!abort.signal.aborted) setState({ error: error.message })
      })
      void refresh()
      const timer = setInterval(refresh, 15000)
      return () => { abort.abort(); clearInterval(timer) }
    }, [])
    return state
  }

  const datasetId = 'plugin:com.savytskyi.example:synthetic'
  const config = {
    version: 1, id: 'synthetic', title: 'Synthetic index', kind: 'timeseries', range: 'MAX', brush: true,
    series: [{ dataset: datasetId, label: 'Synthetic index' }],
  }

  function Series() {
    const { data, error } = useSeries()
    const datasets = useMemo(() => data?.points.length ? [{
      kind: 'series',
      meta: { id: datasetId, title: 'Synthetic index', source: 'Example plugin', unit: 'index', frequency: 'intraday', timeBasis: 'instant' },
      time: data.points.map(point => point[0]),
      value: data.points.map(point => point[1]),
    }] : [], [data])
    let content = h(LoadingState)
    if (error) content = h(ErrorState, { message: error, hint: '' })
    else if (data) content = datasets.length ? h(Chart, { config, datasets }) : h(NoData, { label: 'Waiting for the first scheduled observation.' })
    return h('section', { className: 'space-y-4' },
      h('h1', { className: 'text-2xl font-bold' }, 'Synthetic Research'),
      h('p', { className: 'text-sm text-muted' }, 'Synthetic observations recorded once a minute. No external market data is used.'),
      content)
  }

  function Summary() {
    const { data, error } = useSeries()
    const latest = data?.points.at(-1)
    return h('section', { className: 'rounded-xl border border-edge bg-panel p-4' },
      h(Link, { to: '/plugins/com.savytskyi.example/series', className: 'font-semibold text-accent-text' }, 'Synthetic index'),
      h('p', { className: 'mt-1 text-sm text-muted' }, error ?? (latest ? `Latest synthetic observation: ${latest[1]}` : 'Waiting for an observation.')))
  }

  return { pages: { series: Series, 'shipping-sample': Series }, panels: { pulse: Summary, shipping: Summary } }
}
