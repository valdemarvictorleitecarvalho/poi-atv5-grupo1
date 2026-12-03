// Uso: k6 run [-e NIVEIS=20,50,100] --out csv=resultados/io-bound/<cenario>-k6.csv carga/io-bound.js
import { opcoes, requisitar } from './comum.js';

export const options = opcoes('20,50,100');
export default () => requisitar('http://150.165.85.77:8003/io?sizeKb=256&syncs=4');
