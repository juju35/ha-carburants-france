// ── Illustrated header (list, mini and map cards) ─────────────────────────────
// A fuel station on the right of a 90 px banner: price totem with the cheapest prices the card shows, canopy,
// two pumps and a car filling up, over a sky (sun or moon) and a 10 px road strip edge to edge at the bottom. The
// left of the banner is open sky for the icon, the title and the subtitle. Status of the data:
// ok (prices in stock: the car fills up), idle (no station to show), out (every fuel out of stock), off (no data).
// Short names on the totem, as at the pump.
import { carbBestPrices, carbEsc, carbPlural, carbUnavailable } from "./i18n-helpers.js";
import { CARBURANTS_FUEL_BADGES } from "./fuel-badges.js";
import { cbCarImage } from "./catalogue.js";

// The city car, seen from the side, its nose to the right: a paint and a path each, from back to front, in a frame of its
// own (x 53 to 490, wheels on y = 288). No gradient, no clip and no id: several pictures share a page safely.
const CB_CITY_CAR = [
  ["#0c1726", "M138 84L139 84 156 114Q217 111 269 113C304 114 313 126 369 158L374 159 376 161Q413 165 447 173Q468 177 476 190L485 202 488 213 487 218Q491 228 485 244L487 251 490 256 490 258 467 263 454 261C449 277 434 288 415 288Q392 288 382 273L369 269 366 265 338 265 333 266 185 265 162 265 159 270 146 274Q134 288 115 288C95 288 81 276 76 255L69 254Q56 246 54 239L52.5 213 62 206 63 187 61 186 63 181 72 170 82 156 94 147 99 147 114 132 127 123 108 125Q102 121 132 117L154 114Z"],
  ["#34ab4b", "M295 117 288.6 115.2 282.6 114.1 276.1 113.4 261.5 112.7 246.3 112.4 222.8 112.2 198.4 112.5 181.7 112.9 156 114 153.7 110 151.9 110 154 114 132 117Z"],
  ["#2aa349", "M305.4 121.1 299.9 118.7 294.3 116.8 291.5 116 139.3 116 124.2 118.1 115.2 119.9 109.5 121.6 108.3 122.1 107.3 123 309.4 123Z"],
  ["#209a47", "M320.3 129 307.3 122 108.6 122 107.5 122.7 107.1 123.3 107 123.9 107.3 124.4 108 125 127 123 118.3 129Z"],
  ["#169245", "M330.4 135 318.6 128 119.8 128 114 132 111 135Z"],
  ["#159444", "M340.3 141 328.7 134 112 134 105 141Z"],
  ["#199a43", "M350.2 147 338.6 140 106 140 99 147Z"],
  ["#1c9f43", "M360.4 153 348.5 146 100 146 99 147 94 147 86 153Z"],
  ["#1fa542", "M369 158 358.6 152 87.3 152 82 156 79.9 159 374 159Z"],
  ["#2baf45", "M406.1 165 386.5 162.2 376 161 374 159 369 158 80.6 158 75.6 165Z"],
  ["#41be4b", "M438.1 171 417.3 166.9 399.5 164 76.3 164 71.2 171Z"],
  ["#55cd51", "M457.9 176 452.7 174.3 449.9 173.6 433.5 170 72 170 66.3 177 460.3 177Z"],
  ["#3fc24b", "M470 183 466.8 180.5 462.6 178.1 457.9 176 67.1 176 63 181 62.2 183Z"],
  ["#28b745", "M475.3 189 472 184.8 468.8 182 62.6 182 61 186 63 187 62.9 189Z"],
  ["#18ad41", "M479.8 195 474.6 188 62.9 188 62.6 195Z"],
  ["#16a841", "M479 194 62.6 194 62.3 201 484.2 201Z"],
  ["#14a340", "M485 202 483.5 200 62.3 200 62 206 60.6 207 486.4 207Z"],
  ["#139e40", "M486.1 206 62 206 52.9 212.7 52.9 213 488 213Z"],
  ["#119940", "M487 218 488 213 487.7 212 53.9 212 52.9 212.7 53.1 219 487.4 219Z"],
  ["#0f9440", "M53.2 225 488.5 225 487.9 221 487 218 53 218Z"],
  ["#0e8f3f", "M53.5 231 488.3 231 488.6 225.9 488.4 224 53.2 224Z"],
  ["#0c8a3f", "M53.9 237 487.2 237 488 233.3 488.4 230 53.5 230Z"],
  ["#0a853f", "M54 239 54.8 241 56 243 485.4 243 487.5 236 53.8 236Z"],
  ["#09803f", "M55.4 242 57.7 245.2 61.8 249 486.4 249 485 244 485.7 242Z"],
  ["#077b3e", "M60.6 248 65.5 251.7 69 254 76 255 162.1 255 193 253 304.3 255 489.4 255 487 251 486.1 248Z"],
  ["#05763e", "M76 255 77.6 260.5 177.6 254 69 254ZM360 256 485.9 258.9 490 258 490 256 488.8 254 248.7 254Z"],
  ["None", "M77.6 260.5 84.9 260 77.4 260Z"],
  ["#112334", "M155 117 159 117 157.2 113.9 156 114 139 84 138 84 154 114 153.4 114.1Z"],
  ["#112134", "M117.5 124 127 123 125.6 124 126 124 102 144 99 147 98.4 147 90 154 116 156 151 126 292 130 297 131.2 303.3 133.5 315.5 139.2 330.8 147.7 342.7 154.7 356 163 369 162 318 130 314.9 128.2 308.5 125 302.2 122.4 299 121.2 292.5 119.4 286.1 118.1 282.8 117.6 276.3 117.1 241.6 116.2 212.6 115.9 185.9 116.3 161.7 117.3 139.7 118.9 120.2 121.2 107.1 123.3 107 123.9 107.1 124Z"],
  ["#a2e779", "M124.7 119.4 135 118.3 145.7 117.3 168.1 115.8 191.9 114.8 204.3 114.5 230.3 114.3 257.7 114.6 275.9 115.1 279.7 115.3 287.1 116.1 290.7 116.8 297.5 118.5 300.7 119.5 303.9 120.7 307 122.1 310 123.5 312.9 125.1 315.7 126.9 318.5 128.9 370.5 160.9 371.5 159.1 370 158.2 369 158 357.7 151.4 323.7 131 317.2 127.2 311.1 123.9 305.4 121.1 299.9 118.7 294.3 116.8 288.6 115.2 282.6 114.1 276.1 113.4 269 113 257.8 112.6 243.9 112.4 217.1 112.3 204.3 112.5 179.7 113.3 156.5 114.5 141.4 115.7 127.9 117.6 120.8 118.7 115.2 119.9 110.3 121.3Z"],
  ["#24434c", "M98 148L124 126 146 124 117 149Z"],
  ["#1c3149", "M124 159L126 153 148 128Q152 123 161 123L266 122Q289 122 306 132L355 164 331 166Z"],
  ["#0c1828", "M331 167 355.1 165 355.5 164.8 355.9 164.5 356 164 355.9 163.5 355.5 163.2 306.5 131.2 301.5 128.5 296.1 126.2 290.6 124.3 287.7 123.5 281.9 122.3 278.8 121.8 275.7 121.5 269.3 121.1 266 121 161 122 157.3 122.2 154.9 122.7 152.9 123.3 151 124.2 149.4 125.3 147.9 126.6 125.2 152.3 123.1 158.7 123 159.1 123.2 159.6 123.5 159.9 124 160ZM126.9 153.5 149.3 128 151.2 126.4 152.8 125.5 154.5 124.9 156.5 124.4 158.6 124.1 161 124 269.2 123.1 275.5 123.5 278.5 123.8 284.4 124.8 287.3 125.5 292.8 127.1 295.4 128 300.6 130.2 305.5 132.9 352 163.2 331 165 125.4 158Z"],
  ["#172238", "M126 157L148 130 150 158ZM212 123H240L247 162H218Z"],
  ["#668291", "M159 157L178 134H193L177 158ZM264 160L284 132 296 135 276 161Z", 0.43],
  ["#91d587", "M333 165.5 120 158.5 120 159.5 333 166.5Z"],
  ["#a3e672", "M79 171Q147 168 160 178L182 194Q186 186 203 188L365 195Q421 174 468 203Q452 183 422 181L327 176 115 170Z", 0.5],
  ["#cdf5ac", "M93.9 171.8 105.1 172.1 119.8 172.8 124.2 173.2 132 174.1 138.8 175.3 141.8 176 142.2 174 135.9 172.7 132.3 172.1 124.4 171.2 115.3 170.5 99.7 169.9 87.9 169.8 75 170 75 172ZM397.3 180.3 414.1 181.7 421.4 182.5 428.1 183.5 434.1 184.5 439.4 185.7 444 186.9 447.8 188.2 451 189.7 453.5 191.1 455.3 192.8 456.7 191.2 454.6 189.5 452 187.9 448.5 186.4 444.5 185 439.8 183.7 434.4 182.6 428.4 181.5 421.7 180.6 414.3 179.7 406.2 179 388 177.8 367 177 367 179 377.8 179.3Z"],
  ["#108643", "M160 253 161 221 148 202 140.8 198.5 133.8 195.7 127 193.6 120.3 192.2 113.9 191.5 107.6 191.5 101.5 192.2 95.6 193.7 89.9 195.8 84.3 198.6 79 202.2 73.8 206.4 68.8 211.4 64 217 64 250.7 67.4 253ZM468 255 468 226 450 203 442.9 199.2 436 196.2 429.2 194 422.6 192.5 416.1 191.7 409.7 191.7 403.5 192.5 397.4 194 391.5 196.3 385.7 199.3 380.1 203.1 374.6 207.7 369.2 212.9 364 219 364 255Z"],
  ["#115335", "M120.7 159 119.6 162.2 118.7 165.2 118 168.3 117.4 171.4 117.1 174.4 117 177.5 117.1 180.5 117.4 183.5 117.8 186.4 118.5 189.4 119.4 192.3 120.4 195.2 121.6 194.8 120.5 191.9 119.7 189.1 119.1 186.2 118.6 183.3 118.3 180.4 118.3 177.5 118.4 174.5 118.7 171.6 119.2 168.6 119.9 165.6 120.8 162.5 121.8 159.5 123.1 156.4 124.6 153.3 123.4 152.7 122 155.9ZM235.9 179.7 237.1 190 237.5 195.5 238.1 207.3 238.2 213.6 238.2 227 238 234.1 237.4 249 238.6 249 239.3 234.1 239.5 227 239.5 213.6 239.1 201.2 238.3 189.9 237.8 184.5 236.4 174.7 235.6 170.1 224.6 120.9 223.4 121.1 234.3 170.4ZM362.2 177.4 363.4 182.3 364.2 187.8 364.6 194 364.6 200.9 364.3 208.4 363.5 216.6 362.3 225.4 360.7 234.9 358.8 245.1 356.4 255.9 357.6 256.1 360 245.3 362 235.1 363.5 225.6 364.7 216.7 365.5 208.5 365.9 200.9 365.9 194 365.5 187.7 364.6 182.1 363.4 177.1 361.8 172.7 359.7 168.9 357.3 165.9 354.4 163.5 353.6 164.5 356.4 166.8 358.7 169.7 360.6 173.2Z"],
  ["#1c2a39", "M164 255L197 245 335 248 360 254 367 264H161Z"],
  ["#455166", "M174 255L196 249 336 252 352 256Z"],
  ["#1d2735", "M469 245 467.6 233 463.7 221.6 457.2 211.3 448.7 202.8 438.4 196.3 427 192.4 415 191 403 192.4 391.6 196.3 381.3 202.8 372.8 211.3 366.3 221.6 362.4 233 361 245 361 264 452.9 264 454 261 467 263 469 262.6ZM160.8 267 162 265 169 265 169 245 168.2 232.9 164.7 221.3 158.8 210.8 150.6 201.8 140.7 194.9 129.5 190.4 117.5 188.5 105.4 189.3 93.8 192.8 83.3 198.7 74.3 206.9 67.4 216.8 62.9 228 61 240 61 248.3 63.9 250.6 69 254 76 255 77.2 259.4 78.7 263.4 80.3 267Z"],
  ["#0d1523", "M464 248 462.8 237.1 459.1 226.7 453.3 217.4 445.6 209.7 436.3 203.9 425.9 200.2 415 199 404.1 200.2 393.7 203.9 384.4 209.7 376.7 217.4 370.9 226.7 367.2 237.1 366 248 366 264 452.9 264 454 261 464 262.5ZM159 270 162 265 164 265 164 248 162.8 237.1 159.1 226.7 153.3 217.4 145.6 209.7 136.3 203.9 125.9 200.2 115 199 104.1 200.2 93.7 203.9 84.4 209.7 76.7 217.4 70.9 226.7 67.2 237.1 66 248 66 252.1 69 254 76 255 77.2 259.4 78.7 263.4 80.4 267.2 82 270Z"],
  ["#75ce6d", "M376.5 207.8 381 203.7 385.9 200.2 391.2 197.4 397 195.2 403.2 193.7 409.8 192.9 416.9 192.7 424.5 193.2 432.5 194.4 440.9 196.2 449.8 198.7 450.2 197.3 441.3 194.8 432.8 192.9 424.7 191.7 417 191.2 409.8 191.4 402.9 192.2 396.5 193.8 390.6 196 385.1 198.9 380 202.6 375.4 206.8 371.3 211.8 367.6 217.4 364.3 223.7 365.7 224.3 368.9 218.1 372.5 212.7ZM165.2 224.6 163.4 219.6 161.1 215 158.5 210.8 155.4 207 152 203.7 148.2 200.8 143.9 198.3 139.3 196.2 134.3 194.6 128.9 193.4 123.1 192.6 117 192.3 117 193.7 123 194.1 128.7 194.9 133.9 196 138.8 197.6 143.2 199.6 147.3 202 151 204.8 154.3 208 157.3 211.7 159.8 215.7 162 220.2 163.8 225.1 165.2 230.4 166.3 236.1 167.7 235.9 166.7 230.1Z"],
  ["#151d2b", "M73 187 86 165 104 147 94 147 90 150 77 163 72 170 63 181 61 186 63 187 63 187.8Z"],
  ["#152234", "M458 181Q476 187 482 201L467 198Z"],
  ["#122230", "M475 243 485.2 244.8 485 244 487.1 237.4 488 233.3 488.5 229.5 488.5 224.2 487.9 221 487 218 487.2 217 475 217Z"],
  ["#f3faff", "M483 225 483 233 485 233 485 224 484.9 223.5 484.5 223.1 484 223 478 223 477.5 223.1 477.1 223.5 477 224 477 241 479 241 479 225Z"],
  ["#364451", "M478.3 260.5 490 258 490 256 487 251 472 251 464 260Z"],
  ["#0b6335", "M241 182Q255 175 271 183L267 187H246Z"],
  ["#71cd6e", "M265.8 183.3 266.3 182.8 266.5 182 266.3 181.2 265.8 180.7 265 180.5 247 180.5 246.2 180.7 245.7 181.2 245.5 182 245.7 182.8 246.2 183.3 247 183.5 265 183.5Z"],
  ["#102130", "M316 167L326 158Q317 145 330 147Q344 149 345 160L361 164 359 169 334 166Z"],
  ["#bcc8ce", "M323 154Q326 143 341 155Z"],
  ["#ef3a32", "M63 183L69 175 76 175 71 183ZM75 169L93 150H99L81 169Z"],
  ["#fff5cf", "M462 184L476 191 481 198 470 195Z"],
  ["#121c2c", "M75 248a40 40 0 1 0 80 0a40 40 0 1 0 -80 0ZM375 248a40 40 0 1 0 80 0a40 40 0 1 0 -80 0Z"],
  ["#354153", "M84 248a31 31 0 1 0 62 0a31 31 0 1 0 -62 0ZM384 248a31 31 0 1 0 62 0a31 31 0 1 0 -62 0Z"],
  ["#bcc8ce", "M85 248a30 30 0 1 0 60 0a30 30 0 1 0 -60 0ZM385 248a30 30 0 1 0 60 0a30 30 0 1 0 -60 0Z"],
  ["#101825", "M87 248a28 28 0 1 0 56 0a28 28 0 1 0 -56 0ZM387 248a28 28 0 1 0 56 0a28 28 0 1 0 -56 0Z"],
  ["#bcc8ce", "M114 219 116 219 117 230 113 230ZM125.2 220.8 127 221.6 123.7 232.1 120 230.6ZM134.8 226.8 136.2 228.2 129.1 236.7 126.3 233.9ZM141.4 236 142.2 237.8 132.4 243 130.9 239.3ZM144 247 144 249 133 250 133 246ZM142.2 258.2 141.4 260 130.9 256.7 132.4 253ZM136.2 267.8 134.8 269.2 126.3 262.1 129.1 259.3ZM127 274.4 125.2 275.2 120 265.4 123.7 263.9ZM116 277 114 277 113 266 117 266ZM104.8 275.2 103 274.4 106.3 263.9 110 265.4ZM95.2 269.2 93.8 267.8 100.9 259.3 103.7 262.1ZM88.6 260 87.8 258.2 97.6 253 99.1 256.7ZM86 249 86 247 97 246 97 250ZM87.8 237.8 88.6 236 99.1 239.3 97.6 243ZM93.8 228.2 95.2 226.8 103.7 233.9 100.9 236.7ZM103 221.6 104.8 220.8 110 230.6 106.3 232.1ZM414 219 416 219 417 230 413 230ZM425.2 220.8 427 221.6 423.7 232.1 420 230.6ZM434.8 226.8 436.2 228.2 429.1 236.7 426.3 233.9ZM441.4 236 442.2 237.8 432.4 243 430.9 239.3ZM444 247 444 249 433 250 433 246ZM442.2 258.2 441.4 260 430.9 256.7 432.4 253ZM436.2 267.8 434.8 269.2 426.3 262.1 429.1 259.3ZM427 274.4 425.2 275.2 420 265.4 423.7 263.9ZM416 277 414 277 413 266 417 266ZM404.8 275.2 403 274.4 406.3 263.9 410 265.4ZM395.2 269.2 393.8 267.8 400.9 259.3 403.7 262.1ZM388.6 260 387.8 258.2 397.6 253 399.1 256.7ZM386 249 386 247 397 246 397 250ZM387.8 237.8 388.6 236 399.1 239.3 397.6 243ZM393.8 228.2 395.2 226.8 403.7 233.9 400.9 236.7ZM403 221.6 404.8 220.8 410 230.6 406.3 232.1Z"],
  ["#404e5b", "M95.5 248a19.5 19.5 0 1 0 39 0a19.5 19.5 0 1 0 -39 0ZM395.5 248a19.5 19.5 0 1 0 39 0a19.5 19.5 0 1 0 -39 0Z"],
  ["#bcc8ce", "M96.5 248a18.5 18.5 0 1 0 37 0a18.5 18.5 0 1 0 -37 0ZM396.5 248a18.5 18.5 0 1 0 37 0a18.5 18.5 0 1 0 -37 0Z"],
  ["#172333", "M104 248a11 11 0 1 0 22 0a11 11 0 1 0 -22 0ZM404 248a11 11 0 1 0 22 0a11 11 0 1 0 -22 0Z"],
  ["#a2afb7", "M107 248a8 8 0 1 0 16 0a8 8 0 1 0 -16 0ZM407 248a8 8 0 1 0 16 0a8 8 0 1 0 -16 0Z"],
  ["#132030", "M110 248a5 5 0 1 0 10 0a5 5 0 1 0 -10 0ZM410 248a5 5 0 1 0 10 0a5 5 0 1 0 -10 0Z"],
  ["#ffffff", "M115 244l2 4-2 4-2-4ZM115 245.8l-1.1 2.2 1.1 2.2 1.1-2.2ZM415 244l2 4-2 4-2-4ZM415 245.8l-1.1 2.2 1.1 2.2 1.1-2.2Z"],
];
// The car, its rear bumper at `x`, `w` wide, its wheels on `y`.
const cbCityCar = (x, y, w) => {
  const k = w / 437;
  const parts = CB_CITY_CAR.map(([fill, d, opacity]) => `<path d="${d}" fill="${fill}"${opacity ? ` opacity="${opacity}"` : ""}/>`);
  return `<g transform="translate(${(x - 53 * k).toFixed(2)} ${(y - 288 * k).toFixed(2)}) scale(${k.toFixed(4)} ${k.toFixed(4)})">${parts.join("")}</g>`;
};

export var CARBURANTS_TOTEM_LABELS = { gazole: 'Gazole', sp95: 'SP95', sp98: 'SP98', e10: 'SP95-E10', e85: 'E85', gplc: 'GPLc' };
export var carbUidSeq = 0;
export function carbUid() {
  carbUidSeq += 1;
  return `cb${carbUidSeq}`;
}

// Night picture: forced by illustration_theme, else Home Assistant's dark theme alone (a light theme keeps the day
// picture after sunset).
export function carbIsNight(hass, config) {
  var theme = config?.illustration_theme;
  if (theme === 'night') return true;
  if (theme === 'day') return false;
  return !!hass?.themes?.darkMode;
}

// The totem rows: the cheapest price in stock of the first three fuels shown (`best` from carbBestPrices).
export function carbTotemRows(fuels, best, locale) {
  var fmt = new Intl.NumberFormat(locale, { minimumFractionDigits: 3, maximumFractionDigits: 3 });
  return (fuels || []).slice(0, 3).map((f) => ({
    label: CARBURANTS_TOTEM_LABELS[f.key] || String(f.name || f.key || '').slice(0, 8),
    color: CARBURANTS_FUEL_BADGES[f.key]?.bg || '#8a96a3',
    price: best && best[f.key] != null ? fmt.format(best[f.key]) : null,
  }));
}

// Status of a set of stations: ok when a fuel shown is in stock somewhere, out when every one is out of stock.
export function carbStatus(st, stations, fuels) {
  if (!st || carbUnavailable(st)) return 'off';
  if (!stations || !stations.length) return 'idle';
  var best = carbBestPrices(stations, fuels || []);
  return Object.keys(best).some((k) => best[k] != null) ? 'ok' : 'out';
}

// The picture, drawn in a 320 × 78 frame of which x 150–320 is shown (viewBox), base line at y 78 (top of the
// road strip). The station is drawn at the 200 × 80 scale of its design, then scaled 1.18 into place.
export function carbSceneSvg(uid, status, rows, own) {
  var esc = carbEsc;
  var stars = [[158, 6, 0.7], [168, 24, 0.5], [190, 4, 0.6], [226, 22, 0.45], [252, 6, 0.7], [276, 14, 0.5], [298, 5, 0.6], [314, 16, 0.45]]
    .map(([x, y, r], i) => `<circle class="cb-star${i % 3 ? '' : ' tw'}" cx="${x}" cy="${y}" r="${r}"/>`).join('');
  var list = rows && rows.length ? rows : [{ label: '', color: '#8a96a3', price: null }];
  var h = 10 + list.length * 9.6;
  var totem = `<g class="cb-totem" transform="translate(96 ${56 - h})"><rect class="cb-pole" x="-1.5" y="${h - 4}" width="3" height="22"/>` +
    `<rect class="cb-tbox" x="-22" y="0" width="44" height="${h + 1}" rx="3"/><rect class="cb-thead" x="-22" y="0" width="44" height="7" rx="3"/><rect class="cb-thead" x="-22" y="4" width="44" height="3"/>` +
    '<text class="cb-tprix" y="5.3" text-anchor="middle">PRIX</text>' +
    list.map((r, i) => {
      var y = 9.6 + i * 9.6;
      return `<rect class="cb-trow" x="-19.5" y="${y}" width="39" height="8" rx="1"/><rect x="-19.5" y="${y}" width="2" height="8" fill="${esc(r.color)}"/>` +
        `<text class="cb-tlabel" x="-16" y="${y + 5.3}">${esc(r.label)}</text>` +
        `<text class="cb-tprice${r.price && status !== 'off' ? '' : ' none'}" x="18.4" y="${y + 5.9}" text-anchor="end">${esc(status === 'off' ? '' : r.price || '----')}</text>`;
    }).join('') + '</g>';
  var screen = (x) => {
    if (status === 'out') return '<text class="cb-digits out" y="-21.8" text-anchor="middle">----</text>';
    if (status === 'off') return '';
    if (status === 'ok' && x > 150) {
      return ['12.6', '24.1', '32.4'].map((v, i) => `<text class="cb-digits cb-n${i + 1}" y="-21.8" text-anchor="middle">${v}</text>`).join('');
    }
    return '<text class="cb-digits" y="-21.8" text-anchor="middle">0.00</text>';
  };
  var pump = (x) => `<g transform="translate(${x} 74)"><rect class="cb-pump" x="-7" y="-30" width="14" height="30" rx="2"/>` +
    `<rect class="cb-screen" x="-5" y="-27" width="10" height="7" rx="1"/>${screen(x)}` +
    '<rect class="cb-band" x="-7" y="-14" width="14" height="3"/><path class="cb-hose" d="M7 -18 q5 0 5 6 v8"/>' +
    (status === 'ok' && x > 150 ? '<path class="cb-flow" d="M7 -18 q5 0 5 6 v8"/>' : '') + '</g>';
  var car = status === 'ok'
    ? (cbCarImage(own || {}, 170, 74, 57) ?? cbCityCar(147, 74, 46))
    : '';
  return `<svg class="cb-scene" viewBox="150 0 170 78" preserveAspectRatio="xMaxYMax meet" aria-hidden="true" focusable="false">
    <defs><linearGradient id="cb-glow-${uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3c4" stop-opacity=".55"/><stop offset="1" stop-color="#fff3c4" stop-opacity="0"/></linearGradient></defs>
    <g class="cb-day"><circle class="cb-sunhalo" cx="238" cy="9" r="7"/><circle class="cb-sun" cx="238" cy="9" r="4.4"/><g transform="translate(238 9) scale(0.44)"><path d="M0 -12v-4M0 12v4M-12 0h-4M12 0h4M-8.5 -8.5l-2.8 -2.8M8.5 -8.5l2.8 -2.8M-8.5 8.5l-2.8 2.8M8.5 8.5l2.8 2.8" fill="none" stroke="#ffb512" stroke-width="2.2" stroke-linecap="round"/><path d="M-7 -3Q-5 -8 1 -8" fill="none" stroke="#fff5bf" stroke-linecap="round" stroke-width="1.5"/></g>
      <path class="cb-cloud" d="M158 14a3.4 3.4 0 0 1 5-2.8 4.2 4.2 0 0 1 8 1.2 2.6 2.6 0 0 1 .4 5H160a2.6 2.6 0 0 1-2-3.4Z"/></g>
    <g class="cb-night">${stars}<path class="cb-moon" d="M238 4a5 5 0 1 0 4.4 7.5 4 4 0 1 1-4.4-7.5Z"/></g>
    <path class="cb-hill" d="M150 78C186 70 214 64 252 62.6C278 61.8 300 62 320 62.4V78Z"/>
    <g transform="translate(320 78) scale(1.18) translate(-200 -74)">
      ${totem}
      <rect class="cb-roof" x="122" y="24" width="78" height="7" rx="1"/><rect class="cb-stripe ${status === 'off' ? 'dim' : ''}" x="122" y="29" width="78" height="3"/>
      <rect class="cb-lamp" x="124" y="32" width="76" height="42" fill="url(#cb-glow-${uid})"/>
      <rect class="cb-post" x="132" y="32" width="3" height="42"/><rect class="cb-post" x="190" y="32" width="3" height="42"/>
      ${pump(146)}${pump(178)}${car}
    </g>
  </svg>`;
}

export var CARBURANTS_SCENE_STYLE = [
  '.banner { position: relative; overflow: hidden; height: 90px; color: #0d2a45; container: carb-banner / inline-size; background: linear-gradient(90deg, #f1f8ff 0%, #e2f1fd 34%, #b9def8 70%, #9fd0f3 100%); }',
  '.banner.night { color: #fff; background: linear-gradient(90deg, #1b2f52 0%, #15284a 36%, #0f1f3d 72%, #0a1830 100%); }',
  // The road: a 10 px strip edge to edge, dashed centre line; the scene stands on it.
  '.cb-ground { position: absolute; left: 0; right: 0; bottom: 0; height: 10px; background: #858c94; box-shadow: inset 0 1px 0 #6f767d; }',
  '.cb-ground::after { content: ""; position: absolute; left: 0; right: 0; top: calc(50% - .8px); height: 1.6px; background: repeating-linear-gradient(90deg, rgba(255,255,255,.85) 0 9px, transparent 9px 18px); }',
  '.night .cb-ground { background: #2c323b; box-shadow: inset 0 1px 0 #3a414b; }',
  '.night .cb-ground::after { background: repeating-linear-gradient(90deg, rgba(255,255,255,.45) 0 9px, transparent 9px 18px); }',
  '.cb-scene { position: absolute; right: 0; bottom: 10px; height: calc(100% - 10px); width: min(46cqw, 175px); overflow: hidden; }',
  // The text on the sky, left of the scene.
  '.banner .htext { position: absolute; left: 12px; top: 6px; bottom: 16px; right: calc(min(46cqw, 175px) + 4px); display: flex; align-items: center; gap: 10px; min-width: 0; }',
  '.banner .titles { flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; gap: 1px; align-self: stretch; justify-content: center; }',
  // The status pill right after the title, centred on it (placed by carbFitPill); on a narrow card, its dot alone.
  '.banner .stpill { background: color-mix(in srgb, var(--c) 18%, rgba(255,255,255,.78)); color: color-mix(in srgb, var(--c) 45%, #0d2a45); }',
  '.banner.night .stpill { background: color-mix(in srgb, var(--c) 30%, rgba(8,18,38,.55)); color: color-mix(in srgb, var(--c) 35%, #ffffff); }',
  // Half a Sections view or narrower: a smaller station (the buttons keep the sky above it) and a smaller icon.
  '@container carb-banner (max-width: 300px) { .cb-scene { width: 34cqw; } .banner .htext { right: calc(34cqw + 2px); gap: 8px; }' +
    ' .banner .htext .hbadge { width: 34px; height: 34px; --mdc-icon-size: 20px; } .banner .stpill { position: relative; z-index: 1; } }',
  '@container carb-banner (max-width: 200px) { .banner .stpill { padding: 4px; } .banner .stpill .st-text { display: none; } }',
  '.banner .hname { color: inherit; font-weight: 600; }',
  // The subtitle wraps on two lines at most on a narrow card.
  '.banner .hsub { color: #3b5b78; overflow: hidden; display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow-wrap: anywhere; }',
  '.banner.night .hsub { color: rgba(255,255,255,.78); }',
  '.banner .hbadge { position: relative; background: rgba(255,255,255,.62); box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--c) 22%, transparent); }',
  '.banner.night .hbadge { background: rgba(255,255,255,.12); box-shadow: inset 0 0 0 1px rgba(255,255,255,.14); color: color-mix(in srgb, var(--c) 62%, #fff); }',
  // Buttons on the sky, top right (refresh, detail).
  // 24 px frosted discs on the banner's top line: the detail button in the top-right corner, refresh at its left.
  '.banner .btools { position: absolute; z-index: 2; top: 5px; right: 5px; display: flex; gap: 4px; }',
  '.banner .btools > * { margin: 0 !important; box-sizing: border-box; color: #33506b !important; background: rgba(255,255,255,.55); border-radius: 50%;' +
    ' box-shadow: inset 0 0 0 1px rgba(255,255,255,.7); -webkit-backdrop-filter: blur(4px); backdrop-filter: blur(4px); }',
  '.banner .btools > *:hover { background: rgba(255,255,255,.75); }',
  '.banner.night .btools > * { color: #fff !important; background: rgba(255,255,255,.12); box-shadow: inset 0 0 0 1px rgba(255,255,255,.2); }',
  '.banner.night .btools > *:hover { background: rgba(255,255,255,.22); }',
  '.banner .refresh-btn { --mdc-icon-button-size: 24px; --mdc-icon-size: 16px; --ha-icon-button-size: 24px; width: 24px !important; height: 24px !important; display: grid; place-items: center; }',
  '.banner .zoom { width: 24px; height: 24px; align-self: auto; }',
  // Narrow card: the scene shrinks with the card (meet), the text keeps at least half.
  '.cb-night, .night .cb-day { display: none; }',
  '.night .cb-night { display: inline; }',
  '.cb-sun { fill: #ffd65a; } .cb-sunhalo { fill: #ffd65a; opacity: .28; }',
  '.cb-cloud { fill: #fff; opacity: .9; animation: cb-drift 6s ease-in-out infinite alternate; }',
  '.cb-star { fill: #fff; opacity: .8; } .cb-star.tw { animation: cb-twinkle 3.2s ease-in-out infinite alternate; }',
  '.cb-moon { fill: #f3eed2; }',
  '.cb-hill { fill: #a7d39f; } .night .cb-hill { fill: #1d3a4a; }',
  '.cb-pole { fill: #5f6b7a; }',
  '.cb-tbox { fill: #1d3a5e; } .night .cb-tbox { fill: #1f2a36; }',
  '.cb-thead { fill: #e5484d; }',
  '.cb-tprix { font: 700 4.4px sans-serif; fill: #fff; }',
  '.cb-trow { fill: #0b0f14; }',
  '.cb-tlabel { font: 3.3px sans-serif; fill: #cfd6de; }',
  '.cb-tprice { font: 700 5px monospace; fill: #ffd65a; } .cb-tprice.none { fill: #8a96a3; }',
  '.night .cb-tprice { filter: drop-shadow(0 0 1px #ffb300); } .night .cb-tprice.none { filter: none; }',
  '.cb-roof { fill: #f6f8fa; } .night .cb-roof { fill: #e8ecf0; }',
  '.cb-stripe { fill: #e5484d; } .cb-stripe.dim { fill: #9aa3ae; }',
  '.cb-lamp { display: none; } .night .cb-lamp { display: inline; }',
  '.cb-post { fill: #c9ced6; } .night .cb-post { fill: #9aa3ae; }',
  '.cb-pump { fill: #fff; stroke: #c9ced6; stroke-width: .6; } .night .cb-pump { fill: #d8dce2; stroke: #9aa3ae; }',
  '.cb-screen { fill: #101418; }',
  '.cb-digits { font: 700 4px monospace; fill: #ffd65a; } .cb-digits.out { fill: #ff6b5e; }',
  '.cb-band { fill: #e5484d; }',
  '.cb-hose { stroke: #2a3038; stroke-width: 1.4; fill: none; }',
  '.cb-flow { stroke: #f5b400; stroke-width: .8; fill: none; stroke-dasharray: 1.4 2.2; animation: cb-flow .8s linear infinite; }',
  '.cb-light { fill: #fff2c2; } .night .cb-light { fill: #fffbe6; filter: drop-shadow(0 0 1.4px #fff3b0); }',
  // The pump counter: 12.6, 24.1 then 32.4 litres, again and again.
  // Without animation (reduced motion, a still picture), the last count stays.
  '.cb-n1, .cb-n2 { opacity: 0; }',
  '.cb-n1 { animation: cb-c1 3s steps(1, end) infinite; } .cb-n2 { animation: cb-c2 3s steps(1, end) infinite; } .cb-n3 { animation: cb-c3 3s steps(1, end) infinite; }',
  '@keyframes cb-c1 { 0% { opacity: 1; } 33.34%, 100% { opacity: 0; } }',
  '@keyframes cb-c2 { 0% { opacity: 0; } 33.34% { opacity: 1; } 66.67%, 100% { opacity: 0; } }',
  '@keyframes cb-c3 { 0% { opacity: 0; } 66.67%, 100% { opacity: 1; } }',
  '@keyframes cb-flow { to { stroke-dashoffset: -3.6; } }',
  '@keyframes cb-drift { from { transform: translateX(-3px); } to { transform: translateX(3px); } }',
  '@keyframes cb-twinkle { from { opacity: .3; } to { opacity: 1; } }',
].join('\n');
// Reduced motion for the picture: inside each card's own reduced motion block, which comes last.
export var CARBURANTS_SCENE_REDUCED = '.cb-cloud, .cb-star.tw, .cb-flow, .cb-n1, .cb-n2, .cb-n3 { animation: none !important; }';

// Status colour of the header icon, day and night, banner or classic header.
export var CARBURANTS_STATUS_STYLE = [
  '.hbadge.st-ok { --c: var(--primary-color, #03a9f4); }',
  '.hbadge.st-idle { --c: var(--disabled-text-color, #8a96a3); }',
  '.hbadge.st-out { --c: var(--warning-color, #ffa600); }',
  '.hbadge.st-off { --c: var(--error-color, #db4437); }',
  // Brand badge on the header icon (mini card: the cheapest station's brand), on a white tile.
  '.hbadge .badge { position: absolute; right: -4px; bottom: -4px; width: 18px; height: 18px; border-radius: 5px; padding: 2px; box-sizing: border-box; display: grid; place-items: center; background: #fff; box-shadow: 0 0 0 1px rgba(13,42,69,.16), 0 1px 3px rgba(13,42,69,.18); }',
  '.hbadge .badge img { width: 100%; height: 100%; object-fit: contain; }',
  '.hbadge { position: relative; }',
  // The status pill after the title, in the header icon's colour (classic style; the banner restyles it).
  '.stpill { display: inline-flex; align-items: center; gap: 4px; flex: none; max-width: 100%; box-sizing: border-box; padding: 1px 8px; border-radius: 12px; font-size: 11px; font-weight: 500;' +
    ' line-height: 16px; white-space: nowrap; background: color-mix(in srgb, var(--c) 15%, transparent); color: color-mix(in srgb, var(--c) 50%, var(--primary-text-color)); }',
  '.stpill.st-ok { --c: var(--primary-color, #03a9f4); } .stpill.st-idle { --c: var(--disabled-text-color, #8a96a3); }',
  '.stpill.st-out { --c: var(--warning-color, #ffa600); } .stpill.st-off { --c: var(--error-color, #db4437); }',
  '.stpill .sdot { width: 7px; height: 7px; border-radius: 50%; flex: none; background: var(--c); }',
  '.stpill .st-text { min-width: 0; overflow: hidden; text-overflow: ellipsis; }',
  // The status pill right after the title, its whole label on one line, while the title stays whole beside it
  // (measured by the card, see carbFitPill); otherwise on its own line under a one-line subtitle, and with its dot
  // alone when even that does not fit the header.
  ':is(.tline, .ctline) { display: flex; align-items: center; gap: 8px; min-width: 0; }',
  ':is(.tline, .ctline) > .hname { flex: 0 1 auto; min-width: 0; }',
  ':is(.tline, .ctline) > .stpill { flex: none; max-width: none; }',
  ':is(.tline, .ctline) > .stpill .st-text { white-space: nowrap; overflow: visible; }',
  '.titles.below { display: grid; grid-template-columns: minmax(0, 1fr); align-content: center; }',
  '.titles.below > :is(.tline, .ctline) { display: contents; }',
  '.titles.below > :is(.tline, .ctline) > .stpill { order: 3; justify-self: start; align-self: start; margin-top: 3px; }',
  '.titles.below > .hsub { order: 2; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }',
  '.titles.dot-only > :is(.tline, .ctline) { display: flex; }',
  '.titles.dot-only > :is(.tline, .ctline) > .stpill { order: 0; margin-top: 0; align-self: center; padding: 4px; }',
  '.titles.dot-only > :is(.tline, .ctline) > .stpill .st-text { display: none; }',
  '.titles.below > .hsub { display: block; }',
].join('\n');

// The status pill: the stations count, out of stock, or unavailable data, in the status colour.
export function carbPillLabel(t, status, n, locale) {
  if (status === 'off') return t.unavailable;
  if (status === 'out') return t.out_of_stock;
  var count = Number(n) || 0;
  return `${count} ${carbPlural(t, 'stations', count, locale)}`;
}
export function carbPill(status, label) {
  var l = carbEsc(label);
  return `<span class="stpill st-${status}" role="status" title="${l}" aria-label="${l}"><span class="sdot"></span><span class="st-text">${l}</span></span>`;
}

// The width of an element's whole text in fractional pixels, even while an ellipsis cuts it.
export const carbTextWidth = (el) => {
  const range = document.createRange();
  range.selectNodeContents(el);
  return range.getBoundingClientRect().width || el.scrollWidth;
};

// The header's status pill goes right after the title, on its row, only while the title stays whole and the
// pill's whole label fits beside it; otherwise it takes a line of its own under the subtitle (.below), the title
// whole on its row (cut only when it does not fit alone). There, in the banner, the subtitle keeps one line; if the
// text still does not fit above the ground strip, the pill keeps its dot alone (.dot-only, its label in its tooltip
// and for screen readers). Measured after each render and on each new width, whatever the language: no fixed
// width threshold.
export function carbFitPill(card, root) {
  // A new <ha-card> lays its content out only once it has rendered (a microtask later, Lit): fitted then again,
  // otherwise the pill keeps a place measured at 0 px.
  for (const hc of root?.querySelectorAll?.('ha-card') || []) {
    if (!hc.updateComplete || hc._carbFitWait) continue;
    hc._carbFitWait = true;
    hc.updateComplete.then(() => carbFitPill(card, root));
  }
  if (!card.isConnected) return;
  for (const t of root?.querySelectorAll?.('.titles') || []) {
    const row = t.querySelector('.tline, .ctline');
    const pills = row ? [...row.children].filter((n) => n.matches('.stpill')) : [];
    if (!pills.length || !pills[0].getBoundingClientRect) continue;
    t.classList.remove('below', 'dot-only');
    const name = row.querySelector('.hname');
    const gap = parseFloat(getComputedStyle(row).columnGap) || 0;
    const title = name && getComputedStyle(name).display !== 'none' ? carbTextWidth(name) + gap : 0;
    // A card of 200 px or less: the dot alone beside the title (its label in its tooltip), as in the banner.
    if (card.getBoundingClientRect().width <= 200) {
      t.classList.add('dot-only');
      continue;
    }
    const need = pills.reduce((w, p) => w + p.getBoundingClientRect().width + gap, title - gap);
    if (need > t.getBoundingClientRect().width - 0.5) {
      t.classList.add('below');
      const banner = t.closest('.banner');
      if (banner) {
        const b = banner.getBoundingClientRect();
        // Each element as it shows: its box cut by its ancestors that hide their overflow (a clamped line).
        const out = [...t.querySelectorAll('*')].some((n) => {
          let { top, bottom } = n.getBoundingClientRect();
          for (let p = n.parentElement; p && p !== t; p = p.parentElement) {
            if (getComputedStyle(p).overflowY === 'visible') continue;
            top = Math.max(top, p.getBoundingClientRect().top);
            bottom = Math.min(bottom, p.getBoundingClientRect().bottom);
          }
          return bottom - top > 0.5 && (top < b.top - 0.5 || bottom > b.bottom - 10 + 0.5);
        });
        if (out) t.classList.add('dot-only');
      }
    }
    // A subtitle cut by its ellipsis keeps its whole text in its tooltip.
    const s = t.querySelector('.hsub');
    if (s && (!s.hasAttribute('title') || s.dataset.fit)) {
      const cut = s.scrollWidth > s.clientWidth + 1;
      s.toggleAttribute('data-fit', cut);
      if (cut) s.title = s.textContent.trim();
      else s.removeAttribute('title');
    }
  }
}

// A new width (or the web font loaded): the status pill is fitted again, in the next frame.
export function carbObserve(card) {
  if (typeof ResizeObserver === 'function') {
    card._resize = card._resize || new ResizeObserver((entries) => {
      // The exact width: a CSS breakpoint crossed by a fraction of a pixel changes the header too.
      const w = entries[entries.length - 1].contentRect.width;
      if (w === card._fitWidth) return;
      card._fitWidth = w;
      cancelAnimationFrame(card._fitFrame);
      card._fitFrame = requestAnimationFrame(() => carbFitPill(card, card._root));
    });
    card._resize.observe(card);
  }
  document.fonts?.ready?.then(() => carbFitPill(card, card._root));
}

// Patches `cur` in place to the markup `html`: kept nodes keep their size, their running animations, a loaded
// <img> and the focus, so a state update does not make the card jump (an <img> created again has no height until
// it is decoded, and the sections grid reflows). Children are matched by `data-id`, else by position.
export function carbPatchAttrs(cur, next) {
  for (const { name } of [...cur.attributes]) if (!next.hasAttribute(name)) cur.removeAttribute(name);
  for (const { name, value } of next.attributes) if (cur.getAttribute(name) !== value) cur.setAttribute(name, value);
}
export function carbKey(n) {
  return n?.nodeType === 1 ? n.getAttribute('data-id') : null;
}
// A custom element with no markup inside (ha-icon) draws itself: it is kept as it is while its markup stays the same,
// and replaced by the new one when that changes (its own attributes and content are never compared).
export function carbLeaf(n) {
  return n.nodeType === 1 && n.localName.includes('-') && !n.childNodes.length;
}
export function carbSig(n) {
  return [...n.attributes].map((a) => `${a.name}=${a.value}`).join(' ');
}
export function carbMark(n) {
  if (n.nodeType !== 1) return;
  if (carbLeaf(n)) n._morphSig = carbSig(n);
  else for (const c of n.childNodes) carbMark(c);
}
export function carbPatchChildren(cur, next) {
  const old = [...cur.childNodes];
  const fresh = [...next.childNodes];
  const byKey = new Map();
  for (const o of old) {
    const k = carbKey(o);
    if (k !== null && !byKey.has(k)) byKey.set(k, o);
  }
  const used = new Set();
  fresh.forEach((n, i) => {
    const k = carbKey(n);
    let o = k !== null ? byKey.get(k) : old[i];
    if (!o || o.nodeType !== n.nodeType || o.nodeName !== n.nodeName || used.has(o) || (k === null && carbKey(o) !== null)) o = null;
    const ref = cur.childNodes[i] ?? null;
    if (o && carbLeaf(n) && o._morphSig !== carbSig(n)) o = null;
    if (!o) {
      carbMark(n);
      cur.insertBefore(n, ref);
      return;
    }
    used.add(o);
    if (o !== ref) cur.insertBefore(o, ref);
    if (n.nodeType === 1) {
      if (carbLeaf(n)) return;
      carbPatchAttrs(o, n);
      carbPatchChildren(o, n);
    } else if (o.nodeValue !== n.nodeValue) o.nodeValue = n.nodeValue;
  });
  while (cur.childNodes.length > fresh.length) cur.removeChild(cur.lastChild);
}
export function carbMorph(cur, html) {
  // Not a DOM node (a detached stand-in): written as a whole.
  if (!cur.childNodes) {
    cur.innerHTML = html;
    return;
  }
  const tpl = document.createElement('template');
  tpl.innerHTML = html;
  carbPatchChildren(cur, tpl.content);
}

// The banner: picture, road, then the icon and the titles on the sky, and `tools` at the top right.
export function carbBanner(o) {
  return `<div class="banner${o.night ? ' night' : ''} st-${o.status}"><div class="cb-ground" aria-hidden="true"></div>${carbSceneSvg(o.uid, o.status, o.rows, o.own)}` +
    `<div class="htext">${o.icon}<div class="titles">${o.titles}</div></div>${o.tools ? `<div class="btools">${o.tools}</div>` : ''}</div>`;
}

// Choices of the illustration_theme option, labelled from an editor table.
export function carbIllustrationThemes(editor) {
  return ['auto', 'day', 'night'].map((k) => ({ value: k, label: editor[`illustration_theme_${k}`] }));
}
