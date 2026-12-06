// Continuous takes for the arena return, the descent to the bay, and the coda.
// The edit addresses these tracks with their original 30 Hz source clocks.
export const extraPaths = [
  ['m2_live_arena_return',1,1080,'office',
    [-9,14,38],[.8,9.8,19.5],[4.8,5.8,3],[6.02,7.35,-.52],55,46],
  ['m5_live_grand_return',4,480,'city',
    [285,215,1150],[195,155,915],[-280,110,400],[-210,130,450],52,46],
  ['m6_live_bay_coda',4,780,'city',
    [195,155,915],[45,137,745],[-210,130,450],[-192,141,442],46,43],
];
