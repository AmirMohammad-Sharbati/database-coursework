select a.author_id, sum(s.qty * s.unit_price) as total_revenue FROM author as a join
book as b on a.author_id = b.author_id join sale_item as s on s.book_id = b.book_id Group by a.author_id 
having sum(s.qty * s.unit_price) > 5000;