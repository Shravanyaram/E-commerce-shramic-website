function loadcheckout(){
    fetch('/checkout').then(res=>res.json()).then(data=>{
        var container=document.getElementById('checkout-container')
        var totalele=document.getElementById('total-amount')

        container.innerHTML=''

        if (data.items.length===0){
            container.innerHTML=`<p>Cart is empty</p>`
        }

        for(var i=0; i<data.items.length;i++){
            var item=data.items[i]

            container.innerHTML+=`
            <div>
            <h3>${item.name}</h3>
            <p>Price: ${item.price}</p>
            <p>Quantity: ${item.quantity}</p>
            <p>Subtotal: ${item.subtotal}</p>
            <div>
            `
        }
        container.innerHTML+=`<hr>`
        totalele.innerHTML=`Total Price: Rs. ${data.total_amount}`
      

    })
}

function placeorder(){
    var addressL1 =document.getElementById("address_line1").value
    var addressL2 =document.getElementById("address_line2").value
    var country=document.getElementById("country").value
    var state=document.getElementById("state").value
    var city=document.getElementById("city").value
    var postal_code=document.getElementById("postal_code").value
    var landmark=document.getElementById("landmark").value
    if (!addressL1 || !city || !postal_code){
        alert("please fill required details")
        return
    }

    addressL2=addressL2 || null

    fetch('/place-order',{
        method:'POST',
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
            shipping_address:{
                address_line1:addressL1,
                address_line2: addressL2,
                landmark:landmark,
                city:city,
                state:state,
                country:country,
                postal_code:postal_code
                
            }
        })
    }).then(res=>res.json()).then(data=>{ alert(data.message|| data.error) 
        if (data.message){window.location.href='/orders-page'}
        else{window.location.href='/cart-page'}
    })
}

loadcheckout()