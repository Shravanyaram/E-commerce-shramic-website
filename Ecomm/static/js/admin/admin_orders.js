function loadOrders() {
    fetch('/admin/orders')
    .then(res => res.json())
    .then(data => {

        const tableBody = document.getElementById("orders-table-body");
        tableBody.innerHTML = "";

        for (let i = 0; i < data.length; i++) {

            const order = data[i];

            let buttonHTML = "";

            if (order.status === "placed") {
                buttonHTML = `
                    <button onclick="markDelivered(${order.order_id})">
                        Mark as Delivered
                    </button>
                `;
            } else {
                buttonHTML = `<button disabled>Completed</button>`;
            }

            tableBody.innerHTML += `
                <tr>
                    <td>${order.order_id}</td>
                    <td>${order.user_id}</td>
                    <td>${order.status}</td>
                    <td>${order.ordered_at}</td>
                    <td>${buttonHTML}</td>
                </tr>
            `;
        }
    });
}

function markDelivered(order_id) {

    if (!confirm("Mark this order as delivered?")) return;

    fetch('/admin/mark-delivered/' + order_id, {
        method: 'POST'
    })
    .then(res => res.json())
    .then(data => {
        alert(data.message || data.error);
        loadOrders();
    });
}

loadOrders();