import { useQuery } from '@tanstack/react-query';

import { getHealth } from './api/client';

export function App() {
  const health = useQuery({ queryKey: ['health'], queryFn: getHealth });

  return (
    <div className="app">
      <header className="app-header">
        <h1>FUNDrive AI</h1>
      </header>
      <main>
        <section aria-labelledby="status-heading">
          <h2 id="status-heading">Platform status</h2>
          <p role="status">
            {health.isPending && 'Checking API…'}
            {health.isError && 'API unavailable'}
            {health.data &&
              `API ${health.data.status} - version ${health.data.version} (${health.data.environment})`}
          </p>
        </section>
      </main>
    </div>
  );
}
