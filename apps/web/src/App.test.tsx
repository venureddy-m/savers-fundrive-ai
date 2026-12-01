import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';

import { App } from './App';

function renderApp() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <App />
    </QueryClientProvider>,
  );
}

afterEach(() => {
  vi.restoreAllMocks();
});

test('shows API health from the backend', async () => {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify({ status: 'ok', version: '0.1.0', environment: 'local' }), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    }),
  );

  renderApp();

  expect(await screen.findByText('API ok - version 0.1.0 (local)')).toBeInTheDocument();
});

test('shows a clear message when the API is unavailable', async () => {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify({ title: 'Service Unavailable', status: 503 }), { status: 503 }),
  );

  renderApp();

  expect(await screen.findByText('API unavailable')).toBeInTheDocument();
});
