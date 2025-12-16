const api = (path, opts) => fetch(`/api/${path}`, opts).then(r => r.json());

document.getElementById('addForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const data = Object.fromEntries(fd.entries());
  const res = await fetch('/api/add', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ...data, copies: 1 })
  });
  const json = await res.json();
  document.getElementById('status').innerText = json.ok ? 'Added' : (json.error||'Error');
  loadNotReturned();
});

async function loadNotReturned(){
  const rows = await api('not_returned');
  const el = document.getElementById('notReturned');
  if(!rows || rows.length===0){ el.innerHTML = '<div class="text-sm">No unreturned books</div>'; return }
  el.innerHTML = '<ul class="list-disc pl-5">' + rows.map(r=>`<li>${r.book_name} — ${r.book_id} (student: ${r.student_name||'-'})</li>`).join('') + '</ul>'
}

loadNotReturned();

export {};
