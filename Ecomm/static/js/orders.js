function loadorders() {

    fetch('/orders')
    .then(res => res.json())
    .then(data => {

        var container = document.getElementById('orders-container')
        container.innerHTML = ""

        if (data.length===0) {
            container.innerHTML = `<p>No order Placed</p>`
            return
        }

        for (var i = 0; i < data.length; i++) {

            var order = data[i]
            var color = (i % 2 === 0) ? "order-card-blue" : "order-card-gray"

            var dateObj = new Date(order.ordered_at)
            var formattedDate =
                dateObj.toLocaleDateString('en-GB') + " " +
                dateObj.toLocaleTimeString('en-GB')

            var orderHTML = `
                <div class="${color}">
                    <h3>Status: ${order.status}</h3>
                    <p>Total: Rs. ${order.total_amount}</p>
                    <p>Ordered On: ${formattedDate}</p>
                    <hr>
            `

            for (var j = 0; j < order.items_list.length; j++) {

                var item = order.items_list[j]

                orderHTML += `
                    <div class="order-item-row">
                        <span>
                            Product: ${item.product_name} 
                            | Quantity: ${item.quantity}
                        </span>
                        ${
                            (order.status === "placed" || order.status=== "partially_cancelled")
                            ? `<button onclick="cancelItem(${order.order_id}, ${item.product_id})">
                                    Cancel Order
                               </button>`
                            : ""
                        }
                    </div>
                `
            }

            orderHTML += `
                </div>
                <br>
            `

            container.innerHTML += orderHTML
        }
    })
}

function cancelItem(order_id, product_id){

    fetch(`/cancel-order/${order_id}/${product_id}`,{
        method:"POST"
    })
    .then(res => res.json())
    .then(data => {
        alert(data.message || data.error)
        loadorders()   
    })
}

loadorders()