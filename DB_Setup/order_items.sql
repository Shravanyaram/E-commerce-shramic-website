




create table order_items(
	oi_id serial primary key,
	order_id int not null references orders(order_id) on delete  cascade ,
	product_id int not null,
	price numeric(10,2) not null,
	quantity int check (quantity>0)
)

create index idx_order_items_order_id on order_items(order_id)


create function get_order_items(p_order_id int)
returns table(
	product_id int,
	quantity int,
	price numeric
)
language plpgsql
as $$
begin
return query
	select oi.product_id, oi.quantity, oi.price 
	from order_items oi 
	where oi.order_id=p_order_id;
end;
$$



alter table order_items
add column item_status varchar(20)  default 'active';


insert into order_items (order_id, product_id, price, quantity) values
(1, 1, 99100, 1), (1, 10, 7500, 1),
(2, 11, 3200, 1), (2, 22, 18500, 1),
(3, 1, 99100, 1), (3, 34, 21000, 1),
(4, 1, 99100, 1), (4, 23, 6500, 1),
(5, 10, 7500, 1), (5, 22, 18500, 1),
(6, 34, 21000, 1), (6, 11, 3200, 1),
(7, 1, 99100, 1), (7, 10, 7500, 1),
(8, 22, 18500, 1), (8, 23, 6500, 1),
(9, 11, 3200, 1), (9, 34, 21000, 1),
(10, 6, 82000, 1), (10, 9, 3500, 1),
(11, 7, 22000, 1), (11, 25, 25000, 1),
(12, 29, 1800, 1), (12, 32, 18000, 1),
(13, 6, 82000, 1), (13, 25, 25000, 1),
(14, 7, 22000, 1), (14, 9, 3500, 1),
(15, 29, 1800, 1), (15, 32, 18000, 1),
(16, 6, 82000, 1), (16, 7, 22000, 1),
(17, 25, 25000, 1), (17, 29, 1800, 1),
(18, 9, 3500, 1), (18, 32, 18000, 1),
(19, 14, 13000, 1), (19, 15, 4200, 1),
(20, 16, 6500, 1), (20, 30, 7500, 1),
(21, 14, 13000, 1), (21, 16, 6500, 1),
(22, 14, 13000, 1), (22, 30, 7500, 1),
(23, 15, 4200, 1), (23, 16, 6500, 1),
(24, 30, 7500, 1), (24, 14, 13000, 1),
(25, 15, 4200, 1), (25, 16, 6500, 1),
(26, 14, 13000, 1), (26, 30, 7500, 1),
(27, 15, 4200, 1), (27, 14, 13000, 1),
(28, 18, 18500, 1), (28, 21, 9500, 1),
(29, 19, 22000, 1), (29, 20, 15000, 1),
(30, 33, 32000, 1), (30, 35, 6800, 1),
(31, 18, 18500, 1), (31, 20, 15000, 1),
(32, 21, 9500, 1), (32, 33, 32000, 1),
(33, 19, 22000, 1), (33, 35, 6800, 1),
(34, 18, 18500, 1), (34, 19, 22000, 1),
(35, 21, 9500, 1), (35, 33, 32000, 1),
(36, 20, 15000, 1), (36, 35, 6800, 1);


select * from order_items