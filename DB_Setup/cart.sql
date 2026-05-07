create procedure add_to_cart(p_user_id int, p_product_id int, p_quantity int, p_price numeric)
language plpgsql
as $$
declare p_order_id int;
begin

select order_id into p_order_id from orders where user_id=p_user_id and status='cart' limit 1;
if p_order_id is not null then
	if exists(select 1 from order_items where order_id=p_order_id and product_id=p_product_id) then
	update order_items set quantity=quantity+p_quantity where order_id=p_order_id and product_id=p_product_id;
	else insert into order_items(order_id, product_id, quantity, price) values (p_order_id, p_product_id, p_quantity, p_price);
	end if;
else insert into orders (user_id)values(p_user_id) returning order_id into p_order_id;
	insert into order_items(order_id, product_id, quantity, price) values (p_order_id, p_product_id, p_quantity, p_price);
end if;
end;
$$;

--/////////////////////

create function view_cart(p_user_id int)
returns table(product_id int, quantity int)
language plpgsql
as $$
begin
return query 
select oi.product_id, oi.quantity
from orders o join order_items oi on o.order_id=oi.order_id where o.user_id=p_user_id and o.status='cart';
end;
$$


--///////////////////


create procedure remove_from_cart(p_user_id int, p_product_id int) language plpgsql
as 
$$
declare cur_qty int; 
p_order_id int;
begin
select order_id into p_order_id from orders where user_id=p_user_id and status='cart' limit 1;

if p_order_id is null
then raise exception 'cart not found for this user';
end if;

select quantity into cur_qty from order_items where order_id=p_order_id and product_id=p_product_id limit 1;

if cur_qty is null
then raise exception 'product not found in the cart';
end if;

if cur_qty>1
then update order_items set quantity=cur_qty-1 where product_id=p_product_id and order_id=p_order_id;
else
delete from order_items 
where order_id=p_order_id and product_id=p_product_id;
end if;
end;
$$


--//////////////////////////



select * from orders where status='placed';


drop function checkout

