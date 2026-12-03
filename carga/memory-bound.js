// Uso: k6 run [-e NIVEIS=2,5,10] --out csv=resultados/memory-bound/<cenario>-k6.csv carga/memory-bound.js
import { opcoes, requisitar } from './comum.js';

export const options = opcoes('2,5,10');
export default () => requisitar('http://150.165.85.77:8002/memory?sizeMb=64&holdMs=1000');
