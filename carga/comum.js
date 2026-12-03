// Degraus de taxa fixa (req/s): 15 s subindo + 1 min parado em cada nível, depois 1 min sem carga (5 min no total).
import http from 'k6/http';
import { check } from 'k6';

export const opcoes = (padrao) => {
  const niveis = (__ENV.NIVEIS || padrao).split(',').map(Number);
  return {
    noConnectionReuse: true, // conexão nova a cada requisição, para o balanceamento alcançar os pods novos do HPA
    scenarios: {
      carga: {
        executor: 'ramping-arrival-rate',
        startRate: 0,
        timeUnit: '1s',
        preAllocatedVUs: 20,
        maxVUs: 300,
        stages: [
          ...niveis.flatMap((n) => [{ duration: '15s', target: n }, { duration: '1m', target: n }]),
          { duration: '15s', target: 0 },
          { duration: '1m', target: 0 },
        ],
      },
    },
  };
};

export const requisitar = (url) => {
  const r = http.get(url, { timeout: '45s' });
  check(r, { 'status 200': (x) => x.status === 200 });
};
