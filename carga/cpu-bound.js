// Uso: k6 run [-e NIVEIS=5,15,30] --out csv=resultados/cpu-bound/<cenario>-k6.csv carga/cpu-bound.js
import { opcoes, requisitar } from './comum.js';

export const options = opcoes('5,15,30');
export default () => requisitar('http://150.165.85.77:8001/compute?limit=100000');
