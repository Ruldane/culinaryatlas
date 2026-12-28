/**
 * Draw the countries once, at build time, so that the browser needs no map library.
 * Shapes: Natural Earth (public domain), through the world-atlas package.
 * Run `npm run shapes` after an update of that package.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';

import {
  geoArea,
  geoAzimuthalEqualArea,
  geoCentroid,
  geoDistance,
  geoNaturalEarth1,
  geoPath,
} from 'd3-geo';
import iso from 'i18n-iso-countries';
import { feature } from 'topojson-client';

const require = createRequire(import.meta.url);
const OUTPUT = new URL('../src/features/atlas/shapes/', import.meta.url);
// Natural Earth gives no number to Kosovo.
const WITHOUT_NUMBER = { Kosovo: 'XK' };

/** Return the shapes of the world by country code, at a scale of 1:50 or 1:110 million. */
function load(scale) {
  const world = JSON.parse(readFileSync(require.resolve(`world-atlas/countries-${scale}m.json`)));
  const found = new Map();
  for (const shape of feature(world, world.objects.countries).features) {
    const code = iso.numericToAlpha2(shape.id) ?? WITHOUT_NUMBER[shape.properties.name];
    if (code && !found.has(code)) found.set(code, shape);
  }
  return found;
}

/**
 * Keep the main land, the islands near it, and farther ones of a similar size. France is
 * then not a dot beside Guiana, while New Zealand and Indonesia stay whole.
 */
function mainLand(shape) {
  const { type, coordinates } = shape.geometry;
  if (type === 'Polygon') return shape;
  const parts = coordinates
    .map((rings) => ({ type: 'Polygon', coordinates: rings }))
    .sort((a, b) => geoArea(b) - geoArea(a));
  const [main] = parts;
  const center = geoCentroid(main);
  const reach = Math.max(...main.coordinates[0].map((point) => geoDistance(center, point)));
  const near = parts.filter((part) => {
    const size = geoArea(part) / geoArea(main);
    const distance = geoDistance(center, geoCentroid(part)) / reach;
    return (distance < 1.6 && size > 1 / 400) || (distance < 5 && size > 0.4);
  });
  return { type: 'MultiPolygon', coordinates: near.map((part) => part.coordinates) };
}

/**
 * Remove points closer than `step` to the last one kept, which nobody can see. Moves are
 * relative whole numbers, which halves the size of the file.
 */
function simplify(path, step) {
  return path.replace(/M[^MZ]+Z?/g, (ring) => {
    const points = ring
      .slice(1)
      .replace('Z', '')
      .split('L')
      .map((point) => point.split(',').map(Math.round));
    const kept = [points[0]];
    for (const point of points) {
      const last = kept.at(-1);
      if (Math.hypot(point[0] - last[0], point[1] - last[1]) >= step) kept.push(point);
    }
    if (kept.length < 4) return '';
    const moves = kept
      .slice(1)
      .map(([x, y], index) => `${x - kept[index][0]} ${y - kept[index][1]}`);
    return `M${kept[0].join(' ')}l${moves.join(' ')}z`.replaceAll(' -', '-');
  });
}

function drawOutline(shape) {
  const land = mainLand(shape);
  const [longitude, latitude] = geoCentroid(land);
  const projection = geoAzimuthalEqualArea()
    .rotate([-longitude, -latitude])
    .fitExtent(
      [
        [-500, -500],
        [500, 500],
      ],
      land,
    );
  // Inside a round plate, the corners of a square box would fall on the rim.
  const [[x0, y0], [x1, y1]] = geoPath(projection).bounds(land);
  const scale = Math.min(1, 1180 / Math.hypot(x1 - x0, y1 - y0));
  projection.scale(projection.scale() * scale).translate([0, 0]);
  const [[a, b], [c, d]] = geoPath(projection).bounds(land);
  projection.translate([-(a + c) / 2, -(b + d) / 2]);
  return simplify(geoPath(projection)(land), 13);
}

function save(name, value) {
  const lines = Object.entries(value).map(
    ([key, item]) => `  ${JSON.stringify(key)}: ${JSON.stringify(item)}`,
  );
  writeFileSync(new URL(name, OUTPUT), `{\n${lines.join(',\n')}\n}\n`);
}

const detailed = load(50);
const coarse = load(110);
for (const world of [detailed, coarse]) world.delete('AQ');

const sorted = (shapes) => [...shapes].sort(([a], [b]) => (a < b ? -1 : 1));
save(
  'outlines.json',
  Object.fromEntries(sorted(detailed).map(([code, shape]) => [code, drawOutline(shape)])),
);

const all = { type: 'FeatureCollection', features: [...coarse.values()] };
const projection = geoNaturalEarth1().rotate([-11, 0]).fitWidth(4000, all);
const draw = geoPath(projection);
const height = Math.ceil(draw.bounds(all)[1][1]);
const countries = Object.fromEntries(
  sorted(coarse).map(([code, shape]) => [code, simplify(draw(shape), 4)]),
);
// Too small for the map: a dot stands for them.
const dots = Object.fromEntries(
  sorted(detailed)
    .filter(([code]) => !countries[code])
    .map(([code, shape]) => [code, projection(geoCentroid(shape)).map(Math.round)]),
);
save('world.json', { height, countries, dots });
console.log(
  `${detailed.size} outlines, ${Object.keys(countries).length} countries on the map, ${Object.keys(dots).length} dots`,
);
