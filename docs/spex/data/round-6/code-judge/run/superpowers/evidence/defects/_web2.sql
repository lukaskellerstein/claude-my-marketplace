-- 300 newer invoices, all paid, copied from the 40 real ones (numbers 41..340)
insert into invoice (id,number,year,seq,family_id,family_name,family_email,language,term_id,term_label,issued,due,total,paid_on,reminded_on)
select gen_random_uuid()::text, i.year||'-'||lpad((40+g)::text,4,'0'), i.year, 40+g, i.family_id, i.family_name, i.family_email, i.language, i.term_id, i.term_label, i.issued, i.due, i.total, i.issued, null
from generate_series(1,300) g join invoice i on i.seq = ((g-1)%40)+1 and i.number like '%-%' and i.seq<=40;
