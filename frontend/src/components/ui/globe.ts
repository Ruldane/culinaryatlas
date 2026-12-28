/** Lines of a globe seen from slightly above the equator, in orthographic projection. */

export type Point = readonly [x: number, y: number];

const radians = (degrees: number) => (degrees * Math.PI) / 180;
const TILT = radians(24);
const STEPS = 24;

function project(latitude: number, longitude: number, radius: number): Point {
  const x = Math.cos(latitude) * Math.sin(longitude);
  const y =
    Math.sin(latitude) * Math.cos(TILT) - Math.cos(latitude) * Math.cos(longitude) * Math.sin(TILT);
  // SVG counts y downward.
  return [radius * x, -radius * y];
}

function sample(from: number, to: number, point: (angle: number) => Point): Point[] {
  return Array.from({ length: STEPS + 1 }, (_, step) => point(from + ((to - from) * step) / STEPS));
}

/** Visible part of a parallel. A latitude near the visible pole gives a full circle. */
export function parallel(latitude: number, radius: number): Point[] {
  const angle = radians(latitude);
  // Longitude at which the line passes behind the globe.
  const edge = Math.acos(Math.max(-1, Math.min(1, -Math.tan(angle) * Math.tan(TILT))));
  return sample(-edge, edge, (longitude) => project(angle, longitude, radius));
}

/** Visible part of a meridian, from the north pole down. Longitude is between -90 and 90. */
export function meridian(longitude: number, radius: number): Point[] {
  const angle = radians(longitude);
  const edge = Math.atan2(-Math.cos(angle) * Math.cos(TILT), Math.sin(TILT));
  return sample(Math.PI / 2, edge, (latitude) => project(latitude, angle, radius));
}
