with recursive dates(day) as 
(select '2024-01-01'::date union all 
select (day + interval '1 day')::date from dates where day < '2024-12-31'::date) 
select day from dates where not exists
(select s.sold_on from sale as s where day = s.sold_on) order by day;