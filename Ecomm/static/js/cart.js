function loadcart(){
fetch('/cart')
.then(response => response.json())
.then(data => {

    var container = document.getElementById('cart-container')
    var total_amt = document.getElementById('total-amount')

    container.innerHTML = ""

    if (data.items.length == 0) {
        container.innerHTML = `<p>Cart is Empty</p>`
        total_amt.innerHTML = ''
        return
    }

    for (var i = 0; i < data.items.length; i++) {

        var item = data.items[i]
        var image = ""

        if (item.image_link && item.image_link.length > 0){
            image = item.image_link[0]
        }
        else{
            image="https://picsum.photos/200"
        }

        container.innerHTML += `
            <div>
                <img src="${image}" width="120">
                <h3>${item.name}</h3>
                <p>Price: ${item.price}</p>

                <div>
                    <button onclick="decreaseQty(${item.product_id})">-</button>
                    <span style="margin:0 10px;">${item.quantity}</span>
                    <button onclick="increaseQty(${item.product_id})">+</button>
                </div>

                <p>Subtotal: ${item.sub_total}</p>
            </div>
            
        `
    }

    total_amt.innerHTML = "Total Amount: " + data.Total_amount
})
}


function increaseQty(product_id){
    fetch('/cart/add',{
        method:'POST',
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
            "product_id":product_id,
            "quantity":1
        })
    }).then(res=>res.json()).then(()=>{loadcart()})

}


function decreaseQty(product_id){
    fetch('/cart/remove/'+product_id,{
        method:'DELETE'
        }).then(res=>res.json()).then(()=>{loadcart()})

}

loadcart()