
document.documentElement.classList.add('js');
const q=document.querySelector('#find'), rows=[...document.querySelectorAll('[data-index-term]')];
const norm=s=>s.normalize('NFC').toLowerCase().replace(/[\u200c\u200d]/g,'').replace(/\s+/g,' ').trim();
const bn=n=>String(n).replace(/[0-9]/g,d=>'০১২৩৪৫৬৭৮৯'[+d]);
q.addEventListener('input',()=>{const query=norm(q.value);let count=0;for(const r of rows){const hit=!query||norm(r.dataset.indexTerm).includes(query);r.hidden=!hit;if(hit)count++;}for(const s of document.querySelectorAll('.index-letter'))s.hidden=![...s.querySelectorAll('li')].some(r=>!r.hidden);document.querySelector('#hits').textContent=bn(count)+'টি বিষয়';});
