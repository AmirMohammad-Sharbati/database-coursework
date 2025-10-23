select p.publisher_id, sum(si.qty) as disc_items from publisher as p join
book as b on p.publisher_id = b.publisher_id join 
sale_item as si on b.book_id = si.book_id join
sale as s on s.sale_id = si.sale_id 
where extract(year from s.sold_on) = 2024 and si.unit_price < b.price
group by p.publisher_id order by p.publisher_id;