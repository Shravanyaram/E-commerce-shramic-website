create table orders(
	order_id serial primary key,
	user_id int not null,
	status varchar(20) default 'cart',
	shipping_address jsonb,
	ordered_at timestamp default current_timestamp
)

create index idx_orders_user_status on orders(order_id, status)

--/////////////////////
	
	create procedure place_order(
		p_user_id int,
		p_shipping_address jsonb
		
		)
	language plpgsql
	as $$
	declare p_order_id int;
	begin
	select order_id into p_order_id from orders where user_id=p_user_id and status='cart' limit 1;
	if not exists(select 1 from order_items where order_id=p_order_id)
	then raise exception 'cart is empty';
	end if;
	update orders set status='placed', shipping_address=p_shipping_address, ordered_at=current_timestamp
	where order_id=p_order_id;
	end;
	$$


--////////////////////////////


create function get_user_orders(p_user_id int)
returns table(
order_id int,
status varchar,
ordered_at timestamp
)
language plpgsql
as $$
begin
	return query
	select o.order_id, o.status, o.ordered_at from orders o where o.user_id =p_user_id and o.status <>'cart' order by o.ordered_at desc;
end;
$$

--////////////////////

create procedure cancel_order(
	p_user_id int,
	p_order_id int,
	p_product_id int
)
language plpgsql
as $$
declare v_status varchar;
		v_total_items int;
		v_cancelled_items int;
begin
	select status into v_status
	from orders 
	where user_id=p_user_id and order_id=p_order_id;

	if v_status is null then raise exception 'order not found'; 
	end if;

	if v_status not in ('placed', 'partially_cancelled') then raise exception 'order cannot be cancelled';
	end if;


	update order_items set item_status='cancelled' where product_id=p_product_id and order_id=p_order_id and item_status='active';
	if not found then raise exception 'item doesnot exit or already cancelled';
	end if;
	
	select count(*) into v_total_items from order_items where order_id=p_order_id;

	select count(*) into v_cancelled_items from order_items where order_id=p_order_id and item_status='cancelled';

	if v_cancelled_items=v_total_items then update orders set status='cancelled' where order_id=p_order_id;
	else update orders set status='partially_cancelled' where order_id=p_order_id;
	end if;
	
end;
$$	





insert into orders (user_id, status, shipping_address) select u.user_id, 'delivered', '{"city":"karnataka"}'
from generate_series(2,13) as u(user_id), generate_series(1,3);

drop procedure get_user_orders
drop function get_user_orders
select * from orders

truncate table orders restart identity cascade

update orders set status='delivered' where order_id=4