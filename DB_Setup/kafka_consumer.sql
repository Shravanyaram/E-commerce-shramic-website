create table orders(
	order_id serial primary key,
	user_id int not null,
	status varchar(20) default 'cart',
	shipping_address jsonb,
	ordered_at timestamp default current_timestamp
)

select * from orders




create table users_insert (
    id serial primary key,

    mongo_id text,
    user_id int,
    azure_oid text,
    email text,
    user_name text,
    user_role text,

    created_at timestamp,

    address_line1 text,
    address_line2 text,
    city text,
    state text,
    country text,
    postal_code text,
    landmark text,
    inserted_at timestamp default current_timestamp
);



create table users_insert (
    id serial primary key,

    mongo_id text,
    user_id int,
    azure_oid text,
    email text,
    user_name text,
    user_role text,

    created_at timestamp,

    address_line1 text,
    address_line2 text,
    city text,
    state text,
    country text,
    postal_code text,
    landmark text,
    inserted_at timestamp default current_timestamp
);



create table users_insert (
    id serial primary key,

    mongo_id text,
    user_id int,
    azure_oid text,
    email text,
    user_name text,
    user_role text,

    created_at timestamp,

    address_line1 text,
    address_line2 text,
    city text,
    state text,
    country text,
    postal_code text,
    landmark text,
    inserted_at timestamp default current_timestamp
);


create table users_update (
    id serial primary key,

    mongo_id text,
    user_id int,
    azure_oid text,
    email text,
    user_name text,
    user_role text,

    created_at timestamp,

    address_line1 text,
    address_line2 text,
    city text,
    state text,
    country text,
    postal_code text,
    landmark text,
    inserted_at timestamp default current_timestamp
);

create table users_delete (
    id serial primary key,
	user_id int,
    mongo_id text,

    deleted_at timestamp default current_timestamp
);

select * from users_insert
select * from users_update
select * from users_delete
