// Pure PageRank math, no DOM. Same logic as Konvergiere() in MarkovKetten.py,
// so the iteration counts match the Python code.

// Dead ends (rows with only zeros) get an equal chance of moving to any page.
export function fillDeadEnds(matrix) {
  const N = matrix.length;
  return matrix.map((row) =>
    row.every((value) => value === 0) ? Array(N).fill(1 / N) : row.slice()
  );
}

// S = matrix after fillDeadEnds, d = damping factor from 0 to 1
export function rank(S, d) {
  const N = S.length;
  let r = Array(N).fill(1 / N);
  let iterations = 0;
  while (true) {
    const next = Array(N).fill((1 - d) / N);
    for (let i = 0; i < N; i++) {
      for (let j = 0; j < N; j++) {
        next[j] += d * r[i] * S[i][j];
      }
    }
    let diff = 0;
    for (let j = 0; j < N; j++) {
      diff += Math.abs(next[j] - r[j]);
    }
    r = next;
    if (diff <= 1e-9) return { r, iterations };
    iterations++;
  }
}

// Sum of the ranks of all pages in one group, for example "sink".
export function groupShare(r, groups, group) {
  return r.reduce((sum, value, i) => (groups[i] === group ? sum + value : sum), 0);
}

// The first `count` pages by rank. Pages with the same rank share a place.
export function topPages(r, count) {
  const order = r.map((_, i) => i).sort((a, b) => r[b] - r[a] || a - b);
  const places = [];
  order.slice(0, count).forEach((index, k) => {
    const tied = k > 0 && Math.abs(r[order[k - 1]] - r[index]) < 1e-9;
    places.push({ index, place: tied ? places[k - 1].place : k + 1 });
  });
  return places;
}
