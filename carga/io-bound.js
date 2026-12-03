// Uso: k6 run [-e NIVEIS=15,30,60] --out csv=resultados/io-bound/<cenario>-k6.csv carga/io-bound.js
import { opcoes, requisitar } from './comum.js';

export const options = opcoes('15,30,60');
export default () => requisitar('http://150.165.85.77:8003/io?sizeKb=256&syncs=4');
