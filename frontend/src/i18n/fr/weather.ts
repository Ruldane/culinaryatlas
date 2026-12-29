import type { weather as en } from '../en/weather';

export const weather: Record<keyof typeof en, string> = {
  'kitchen.weather': 'La météo dans l’assiette',
  'kitchen.weather.text': 'Que mange-t-on ailleurs sous la même pluie ?',
  'weather.title': 'La météo dans l’assiette',
  'weather.text':
    'Regardez par la fenêtre, et dites ce que vous voyez. Quelque part, un pays entier connaît ce temps par cœur, et sait quoi cuisiner.',
  'weather.sky': 'Le ciel',
  'weather.sky.sun': 'Soleil',
  'weather.sky.clouds': 'Nuages',
  'weather.sky.rain': 'Pluie',
  'weather.sky.snow': 'Neige',
  'weather.temperature': 'Température',
  'weather.degrees': '{degrees} °C',
  'weather.month': 'Mois',
  'weather.found': 'Le même ciel que vous : {countries}.',
  'weather.none': 'Pas encore de recette ici, pour aucun pays.',
  'weather.usual': 'En {month} : {degrees} °C et {rain} mm de pluie.',
  'weather.honest': 'Ce sont les mois habituels de pays entiers, pas la météo du jour.',
  'weather.license': 'Open Database License',
};
