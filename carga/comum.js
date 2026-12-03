// Degraus de taxa fixa (req/s): 1 min subindo + 3 min parado em cada nível, depois 5 min sem carga.
import http from 'k6/http';
import { check } from 'k6';

export const opcoes = (padrao) => {
  const niveis = (__ENV.NIVEIS || padrao).split(',').map(Number);
  return {
    scenarios: {
      carga: {
        executor: 'ramping-arrival-rate',
        startRate: 0,
        timeUnit: '1s',
        preAllocatedVUs: 20,
        maxVUs: 300,
        stages: [
          ...niveis.flatMap((n) => [{ duration: '1m', target: n }, { duration: '3m', target: n }]),
          { duration: '1m', target: 0 },
          { duration: '4m', target: 0 },
        ],
      },
    },
  };
};

export const requisitar = (url) => {
  const r = http.get(url, { timeout: '45s' });
  check(r, { 'status 200': (x) => x.status === 200 });
};
