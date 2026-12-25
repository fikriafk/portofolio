// Each clan flies, burns and endures differently. Numbers are for a grown dragon under a rider.
export const CLAN = {
  tide: { name: 'Tide', hp: 130, v: 1, turn: 1, dmg: 14, cd: .30, wind: 1, home: 0, bolt: [1, .34, .10], tint: null, ui: '#5fd0c8' },
  ember: { name: 'Ember', hp: 140, v: .97, turn: .92, dmg: 21, cd: .44, wind: .9, home: 0, bolt: [1, .30, .05], tint: [[.85, .62, .22], [1.6, .20, .10], [1.5, .16, .10]], ui: '#ff7a3c' },
  moss: { name: 'Moss', hp: 190, v: .93, turn: .92, dmg: 15, cd: .34, wind: 1.1, home: 0, bolt: [.42, 1, .14], tint: [[1.0, .80, .20], [.42, .95, .16], [.34, .80, .20]], ui: '#9bd05a' },
  violet: { name: 'Storm', hp: 110, v: 1.04, turn: 1.08, dmg: 8, cd: .15, wind: 1, home: 4, bolt: [.60, .26, 1], tint: [[.95, .40, .62], [.62, .20, .92], [.52, .12, .98]], ui: '#a884ff' },
  pearl: { name: 'Bone', hp: 95, v: 1.17, turn: 1.2, dmg: 12, cd: .27, wind: 1.35, home: 0, bolt: [.55, .85, 1], tint: [[.75, .52, .42], [1.9, 1.9, 1.75], [1.7, 1.8, 2.0]], ui: '#e8e4d2' },
  old: { name: 'The Old One', hp: 1000, v: 1.08, turn: .6, dmg: 48, cd: .62, wind: 1.7, home: 2, size: 2.1, bolt: [.25, 1, .75], tint: [[.50, .62, .44], [.42, .62, .50], [.40, .55, .62]], ui: '#7fe0c0' },
};
export const NAMES = { ember: ['Bara', 'Arang', 'Unggun', 'Lahar', 'Jelaga', 'Merapi'], moss: ['Lumut', 'Rimba', 'Pakis', 'Waringin', 'Belukar', 'Lontar'], violet: ['Guntur', 'Senja', 'Kilat', 'Halimun', 'Badai', 'Petang'], pearl: ['Embun', 'Buih', 'Kapur', 'Purnama', 'Karang', 'Garam'] };
export const ALPHA = { ember: 'Raja Lahar', moss: 'Tetua Rimba', violet: 'Ratu Guntur', pearl: 'Sang Tulang' };
