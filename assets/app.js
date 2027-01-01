const grid = document.querySelector('#video-grid');
const cards = Array.from(grid.querySelectorAll('.video-card'));
const search = document.querySelector('#search');
const category = document.querySelector('#category-filter');
const board = document.querySelector('#board-filter');
const status = document.querySelector('#status-filter');
const count = document.querySelector('#results-count');
const empty = document.querySelector('#empty-state');
const clear = document.querySelector('#clear-filters');

function applyFilters() {
  const query = search.value.trim().toLowerCase();
  let visible = 0;

  cards.forEach((card) => {
    const matchesSearch = !query || card.dataset.search.includes(query);
    const matchesCategory = !category.value || card.dataset.category === category.value;
    const matchesBoard = !board.value || card.dataset.board === board.value;
    const matchesStatus = !status.value || card.dataset.status === status.value;
    const show = matchesSearch && matchesCategory && matchesBoard && matchesStatus;
    card.hidden = !show;
    if (show) visible += 1;
  });

  count.textContent = `Showing ${visible} of ${cards.length} entries`;
  empty.hidden = visible !== 0;
}

[search, category, board, status].forEach((control) => {
  control.addEventListener(control === search ? 'input' : 'change', applyFilters);
});

clear.addEventListener('click', () => {
  search.value = '';
  category.value = '';
  board.value = '';
  status.value = '';
  applyFilters();
  search.focus();
});

// Only one video plays at a time, keeping the library comfortable on mobile.
document.querySelectorAll('video').forEach((video) => {
  video.addEventListener('play', () => {
    document.querySelectorAll('video').forEach((other) => {
      if (other !== video) other.pause();
    });
  });
});

applyFilters();
