select p.publisher_id from publisher as p 
join book as b on p.publisher_id = b.publisher_id 
join sale_item as si on b.book_id = si.book_id 
join sale as s on s.sale_id = si.sale_id 
where extract(year from s.sold_on) = 2024 group by p.publisher_id
having sum(si.qty) filter(where si.unit_price < b.price) > 0.25 * sum(si.qty);