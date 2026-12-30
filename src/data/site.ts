// Every business fact on the site lives here. Change it once, it changes everywhere.
export const site = {
  name: 'Saini Developers',
  url: 'https://sainidevelopers.com',
  email: 'Sainirahul0910@gmail.com',
  people: [
    { name: 'Rahul Saini', tel: '+917023504327', show: '+91 70235 04327' },
    { name: 'Ganesh Saini', tel: '+919850484327', show: '+91 98504 84327' },
  ],
  whatsapp: '917023504327',
  // Office address: add { street, locality, postalCode } here and it appears on Contact, in the footer and in the search data.
  address: null as null | { street: string; locality: string; postalCode: string },
  years: '30+', projects: '100+', team: '60+',
  renovationMin: 800,
  builders: ['Lodha', 'Jhamtani Group', 'Gera', 'Godrej', 'VTP Realty'],
};
// Builder logos, as the companies publish them. size is the width shown, in % of the tile, set so they look equally big.
// A builder with no entry here shows as text.
export const builderLogos: Record<string, { file: string; name: string; w: number; h: number; size: number }> = {
  'Lodha': { file: 'lodha', name: 'Lodha', w: 480, h: 76, size: 62 },
  'Jhamtani Group': { file: 'jhamtani', name: 'Jhamtani', w: 480, h: 152, size: 70 },
  'Gera': { file: 'gera', name: 'Gera Developments', w: 364, h: 114, size: 60 },
  'Godrej': { file: 'godrej-properties', name: 'Godrej Properties', w: 480, h: 99, size: 68 },
  'VTP Realty': { file: 'vtp-realty', name: 'VTP Realty', w: 198, h: 203, size: 38 },
};
// Add a project: copy the block, put its photo in public/img, set photo:true when it is a real site photo.
export const projects = [
  {
    name: 'Ace Atmosphere', builder: 'Jhamtani Group', place: 'Ravet, Pimpri-Chinchwad',
    img: '/img/ace-atmosphere', alt: 'Artist’s impression of the Ace Atmosphere tower by Jhamtani Group in Ravet at sunset',
    credit: 'Artist’s impression of the building', scope: '',
  },
];
export const services = [
  { slug: 'floor-tile-fitting-pune', name: 'Floor tiles', img: 'floor', short: 'Vitrified, porcelain and large-format floors, wood-finish planks and skirting.', alt: 'Large marble-look porcelain floor tiles in a sunlit room' },
  { slug: 'bathroom-tile-work-pune', name: 'Bathroom tiles', img: 'bath', short: 'Wall and floor tiling with falls to the drain, niches and mitred corners.', alt: 'Bathroom with large stone-look tiles and marble-look slabs behind a fluted wood basin unit' },
  { slug: 'kitchen-tiles-granite-platform-pune', name: 'Kitchens', img: 'kitchen', short: 'Granite platforms, sink cut-outs, and the tiled wall behind them.', alt: 'Kitchen with a black granite platform and handmade-look wall tiles' },
  { slug: 'granite-work-pune', name: 'Granite', img: 'granite', short: 'Platforms, stairs, thresholds, window sills and counters.', alt: 'Close view of a black granite platform edge and sink' },
  { slug: 'marble-flooring-pune', name: 'Marble', img: 'lobby', short: 'Marble floors, borders and staircases for homes and lobbies.', alt: 'Marble lobby floor with a green border leading to a staircase' },
];
export const nav = [
  ['Renovation', '/tile-renovation-pune-pcmc/'], ['Services', '/services/'], ['For builders', '/tile-contractor-for-builders-pune/'],
  ['Projects', '/projects/'], ['Tools', '/tools/'], ['Contact', '/contact/'],
];
export const areas = {
  'Pimpri-Chinchwad (PCMC)': ['Ravet', 'Wakad', 'Tathawade', 'Punawale', 'Hinjewadi', 'Pimple Saudagar', 'Pimple Nilakh', 'Pimpri', 'Chinchwad', 'Nigdi', 'Akurdi', 'Moshi', 'Bhosari'],
  'Pune West': ['Baner', 'Balewadi', 'Aundh', 'Bavdhan', 'Pashan', 'Kothrud', 'Warje'],
  'Pune East': ['Kharadi', 'Viman Nagar', 'Wagholi', 'Hadapsar', 'Magarpatta', 'Kalyani Nagar', 'Koregaon Park'],
  'Pune South': ['Kondhwa', 'Undri', 'NIBM', 'Bibwewadi', 'Katraj', 'Sinhagad Road'],
};
export const wa = (t: string) => `https://wa.me/${site.whatsapp}?text=${encodeURIComponent(t)}`;
